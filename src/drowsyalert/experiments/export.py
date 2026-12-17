"""Pure, deterministic Markdown and CSV exporters for saved experiment results."""

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from drowsyalert.utils.files import file_sha256, finite_float, write_csv_rows

METHOD_ORDER = ("A", "B", "C")
METHOD_LABELS = {
    "A": "A: PERCLOS",
    "B": "B: PERCLOS + yawn",
    "C": "C: PERCLOS + head pose",
}
PARTITION_SCOPE_LABELS = {"validation": "validation-only", "test": "held-out test"}
AXIS_UNITS = {
    "window_seconds": "window_seconds (s)",
    "min_valid_seconds": "min_valid_seconds (s)",
    "min_coverage": "min_coverage (ratio)",
    "perclos_threshold": "perclos_threshold (ratio)",
    "combined_perclos_threshold": "combined_perclos_threshold (ratio)",
    "closed_seconds": "closed_seconds (s)",
    "max_gap_seconds": "max_gap_seconds (s)",
    "ear_threshold": "ear_threshold (ratio)",
    "yawn_threshold": "yawn_threshold (ratio)",
    "yawn_seconds": "yawn_seconds (s)",
    "head_down_degrees": "head_down_degrees (deg)",
    "head_down_seconds": "head_down_seconds (s)",
}
COMPARISON_CSV_FIELDS = (
    "dataset_id",
    "split_id",
    "partition",
    "partition_scope",
    "method_id",
    "method_label",
    "clips",
    "reference_events",
    "alert_episodes",
    "tp",
    "fp",
    "fn",
    "precision",
    "recall",
    "f1",
    "false_alarms_per_valid_hour",
    "detected_events",
    "missed_events",
    "mean_detected_latency_seconds",
    "median_detected_latency_seconds",
    "system_accuracy",
    "observed_only_accuracy",
    "coverage",
    "valid_seconds",
    "eligible_seconds",
    "mean_processing_ms",
    "plan_sha256",
    "source_sha256",
)


def partition_scope_label(partition: str | None) -> str:
    """Map a split partition name to an explicit scope label."""
    if not partition:
        raise ValueError("Experiment artifact is missing required 'partition'")
    return PARTITION_SCOPE_LABELS.get(partition, str(partition))


def method_label(method_id: str) -> str:
    """Return the canonical human-readable label for a comparison method ID."""
    return METHOD_LABELS.get(method_id, method_id)


def format_cew_markdown(
    data: Mapping[str, Any], *, source_sha256: str | None = None
) -> str:
    """Format CEW held-out classification metrics as a deterministic Markdown report."""
    metrics, classes, per_class, confusion = _parse_cew_metrics(data)
    target = data.get("accuracy_target")
    target_text = "N/A"
    if isinstance(target, Mapping):
        threshold = finite_float(target.get("threshold"))
        met = target.get("met")
        if threshold is not None and isinstance(met, bool):
            target_text = f"{threshold:.2f} (met: {'yes' if met else 'no'})"

    provenance = [
        ("Protocol", _md_str(data.get("protocol"))),
        ("Selected by", _md_str(data.get("selected_by"))),
        ("Selected epoch", _md_int(data.get("selected_epoch"))),
        ("Decision rule", _md_str(data.get("decision_rule"))),
        ("Device", _md_str(data.get("device"))),
        ("Accuracy target (ratio)", target_text),
        ("Checkpoint SHA-256", _md_code(data.get("checkpoint_sha256"))),
        ("Manifest SHA-256", _md_code(data.get("manifest_sha256"))),
        ("Metrics file SHA-256", _md_code(source_sha256)),
    ]
    class_rows = [
        (
            "Overall",
            _md_int(metrics.get("images")),
            _md_float(metrics.get("accuracy")),
            _md_float(metrics.get("macro_f1")),
            "N/A",
            "N/A",
            "N/A",
        ),
        *(
            (
                name,
                _md_int((per_class.get(name) or {}).get("support")),
                "N/A",
                "N/A",
                _md_float((per_class.get(name) or {}).get("precision")),
                _md_float((per_class.get(name) or {}).get("recall")),
                _md_float((per_class.get(name) or {}).get("f1")),
            )
            for name in classes
        ),
    ]
    confusion_rows = [
        (
            name,
            *(
                _md_int(
                    confusion[i][j]
                    if i < len(confusion) and j < len(confusion[i])
                    else None
                )
                for j in range(len(classes))
            ),
        )
        for i, name in enumerate(classes)
    ]
    return "\n".join(
        [
            "# CEW Held-Out Eye Classification Summary",
            "",
            "## Provenance and Configuration",
            "",
            _markdown_table(("Field", "Value"), provenance, ("l", "l")),
            "",
            "## Classification Metrics",
            "",
            _markdown_table(
                (
                    "Scope / Class",
                    "Images / Support (count)",
                    "Accuracy (ratio)",
                    "Macro F1 (ratio)",
                    "Precision (ratio)",
                    "Recall (ratio)",
                    "F1 (ratio)",
                ),
                class_rows,
                ("l", "r", "r", "r", "r", "r", "r"),
            ),
            "",
            "## Confusion Matrix (image counts)",
            "",
            _markdown_table(
                ("Actual \\ Predicted", *(f"Predicted {n}" for n in classes)),
                confusion_rows,
                ("l", *("r" for _ in classes)),
            ),
            "",
        ]
    )


def cew_csv_rows(
    data: Mapping[str, Any], *, source_sha256: str | None = None
) -> tuple[tuple[str, ...], list[dict[str, str]]]:
    """Build deterministic CSV fields and rows for CEW held-out metrics."""
    metrics, classes, per_class, confusion = _parse_cew_metrics(data)
    pred_fields = tuple(f"pred_{name}" for name in classes)
    fields = (
        "row_kind",
        "class_name",
        "images_or_support",
        "accuracy",
        "macro_f1",
        "precision",
        "recall",
        "f1",
        *pred_fields,
        "protocol",
        "selected_by",
        "selected_epoch",
        "decision_rule",
        "checkpoint_sha256",
        "manifest_sha256",
        "source_sha256",
    )
    shared = {
        key: _csv_val(source_sha256 if key == "source_sha256" else data.get(key))
        for key in (
            "protocol",
            "selected_by",
            "selected_epoch",
            "decision_rule",
            "checkpoint_sha256",
            "manifest_sha256",
            "source_sha256",
        )
    }
    rows: list[dict[str, str]] = [
        {
            "row_kind": "overall",
            "class_name": "all",
            "images_or_support": _csv_val(metrics.get("images")),
            "accuracy": _csv_val(metrics.get("accuracy")),
            "macro_f1": _csv_val(metrics.get("macro_f1")),
            "precision": "",
            "recall": "",
            "f1": "",
            **{field: "" for field in pred_fields},
            **shared,
        }
    ]
    for row_idx, name in enumerate(classes):
        stats = per_class.get(name) or {}
        counts = confusion[row_idx] if row_idx < len(confusion) else []
        rows.append(
            {
                "row_kind": "per_class",
                "class_name": name,
                "images_or_support": _csv_val(stats.get("support")),
                "accuracy": "",
                "macro_f1": "",
                "precision": _csv_val(stats.get("precision")),
                "recall": _csv_val(stats.get("recall")),
                "f1": _csv_val(stats.get("f1")),
                **{
                    f"pred_{col}": _csv_val(counts[i] if i < len(counts) else None)
                    for i, col in enumerate(classes)
                },
                **shared,
            }
        )
    return fields, rows


def format_comparison_markdown(
    data: Mapping[str, Any], *, source_sha256: str | None = None
) -> str:
    """Format A/B/C video comparison metrics as a deterministic Markdown table."""
    methods, scope = _parse_comparison(data)
    clip_ids = data.get("clip_ids")
    provenance = [
        ("Partition scope", scope),
        ("Partition", _md_str(data.get("partition"))),
        ("Dataset ID", _md_str(data.get("dataset_id"))),
        ("Split ID", _md_str(data.get("split_id"))),
        ("Clips (count)", _md_int(len(clip_ids) if isinstance(clip_ids, list) else None)),
        ("Batch plan SHA-256", _md_code(data.get("plan_sha256"))),
        ("Comparison file SHA-256", _md_code(source_sha256)),
    ]
    headers = (
        "Method",
        "Scope",
        "Clips (count)",
        "Ref Events (count)",
        "Alerts (count)",
        "TP (count)",
        "FP (count)",
        "FN (count)",
        "Precision (ratio)",
        "Recall (ratio)",
        "F1 (ratio)",
        "False Alarms (events/valid-h)",
        "Mean Detected Latency (s)",
        "Median Detected Latency (s)",
        "Primary System Accuracy (ratio)",
        "Observed-Only Accuracy (ratio)",
        "Coverage (ratio)",
        "Mean Processing (ms/frame)",
    )
    table_rows = []
    for method_id, s in methods:
        ev = s.get("event_metrics") or {}
        lat = s.get("latency") or {}
        cov = s.get("coverage") or {}
        sys_acc = s.get("system_accuracy") or {}
        proc = s.get("processing") or {}
        table_rows.append(
            (
                method_label(method_id),
                scope,
                _md_int(s.get("clips")),
                _md_int(s.get("reference_events")),
                _md_int(s.get("alert_episodes")),
                _md_int(ev.get("tp")),
                _md_int(ev.get("fp")),
                _md_int(ev.get("fn")),
                _md_float(ev.get("precision")),
                _md_float(ev.get("recall")),
                _md_float(ev.get("f1")),
                _md_float(ev.get("false_alarms_per_valid_hour"), 2),
                _md_float(lat.get("mean_seconds"), 3, " s"),
                _md_float(lat.get("median_seconds"), 3, " s"),
                _md_float(sys_acc.get("accuracy")),
                _md_float(sys_acc.get("observed_only_accuracy")),
                _md_float(cov.get("coverage")),
                _md_float(proc.get("mean_processing_ms"), 2, " ms"),
            )
        )
    return "\n".join(
        [
            f"# Video A/B/C Method Comparison ({scope})",
            "",
            "## Scope and Provenance",
            "",
            _markdown_table(("Field", "Value"), provenance, ("l", "l")),
            "",
            "## Method Comparison",
            "",
            _markdown_table(headers, table_rows, ("l", "l", *("r" for _ in headers[2:]))),
            "",
            (
                "Notes: Detected latency is reported only for matched reference events. "
                "Primary system accuracy counts UNKNOWN bins as errors."
            ),
            "",
        ]
    )


def comparison_csv_rows(
    data: Mapping[str, Any], *, source_sha256: str | None = None
) -> tuple[tuple[str, ...], list[dict[str, str]]]:
    """Build deterministic CSV fields and rows for A/B/C video comparison metrics."""
    methods, scope = _parse_comparison(data)
    rows = []
    for method_id, s in methods:
        ev = s.get("event_metrics") or {}
        lat = s.get("latency") or {}
        cov = s.get("coverage") or {}
        sys_acc = s.get("system_accuracy") or {}
        proc = s.get("processing") or {}
        rows.append(
            {
                "dataset_id": _csv_val(data.get("dataset_id")),
                "split_id": _csv_val(data.get("split_id")),
                "partition": _csv_val(data.get("partition")),
                "partition_scope": scope,
                "method_id": method_id,
                "method_label": method_label(method_id),
                "clips": _csv_val(s.get("clips")),
                "reference_events": _csv_val(s.get("reference_events")),
                "alert_episodes": _csv_val(s.get("alert_episodes")),
                "tp": _csv_val(ev.get("tp")),
                "fp": _csv_val(ev.get("fp")),
                "fn": _csv_val(ev.get("fn")),
                "precision": _csv_val(ev.get("precision")),
                "recall": _csv_val(ev.get("recall")),
                "f1": _csv_val(ev.get("f1")),
                "false_alarms_per_valid_hour": _csv_val(ev.get("false_alarms_per_valid_hour")),
                "detected_events": _csv_val(lat.get("detected_events")),
                "missed_events": _csv_val(lat.get("missed_events")),
                "mean_detected_latency_seconds": _csv_val(lat.get("mean_seconds")),
                "median_detected_latency_seconds": _csv_val(lat.get("median_seconds")),
                "system_accuracy": _csv_val(sys_acc.get("accuracy")),
                "observed_only_accuracy": _csv_val(sys_acc.get("observed_only_accuracy")),
                "coverage": _csv_val(cov.get("coverage")),
                "valid_seconds": _csv_val(cov.get("valid_seconds")),
                "eligible_seconds": _csv_val(cov.get("eligible_seconds")),
                "mean_processing_ms": _csv_val(proc.get("mean_processing_ms")),
                "plan_sha256": _csv_val(data.get("plan_sha256")),
                "source_sha256": _csv_val(source_sha256),
            }
        )
    return COMPARISON_CSV_FIELDS, rows


def format_sweep_markdown(
    data: Mapping[str, Any],
    *,
    top_k: int = 5,
    min_coverage: float | None = None,
    source_sha256: str | None = None,
) -> str:
    """Format top-K validation sweep candidates as a deterministic Markdown table."""
    selected, axes, scope, cov_limit = _select_top_sweep_candidates(
        data, top_k=top_k, min_coverage=min_coverage
    )
    search_space = data.get("search_space") or {}
    generated = search_space.get("generated_candidates")
    if generated is None and isinstance(data.get("candidates"), list):
        generated = len(data["candidates"])

    provenance = [
        ("Partition scope", scope),
        ("Partition", _md_str(data.get("partition"))),
        ("Dataset ID", _md_str(data.get("dataset_id"))),
        ("Split ID", _md_str(data.get("split_id"))),
        ("Code revision", _md_str(data.get("code_revision"))),
        ("Generated candidates (count)", _md_int(generated)),
        ("Min coverage filter (ratio)", f">= {cov_limit:.2f}" if cov_limit is not None else "none"),
        ("Top-K shown (count)", str(len(selected))),
        ("Batch plan SHA-256", _md_code(data.get("plan_sha256"))),
        ("Annotations SHA-256", _md_code(data.get("annotations_sha256"))),
        ("Base config SHA-256", _md_code(data.get("base_config_sha256"))),
        ("Sweep SHA-256", _md_code(data.get("sweep_sha256"))),
        ("Sweep file SHA-256", _md_code(source_sha256)),
    ]
    headers = (
        "Rank",
        "Candidate ID",
        "Index",
        "Config SHA-256",
        *(AXIS_UNITS.get(f, f) for f in axes),
        "Total TP (count)",
        "Total FP (count)",
        "Total FN (count)",
        "Mean F1 (ratio)",
        "Min F1 (ratio)",
        "Min Coverage (ratio)",
        "Max False Alarms (events/valid-h)",
        "Mean Detected Latency (s)",
    )
    table_rows = [
        (
            str(rank),
            _md_str(cand.get("candidate_id")),
            _md_int(cand.get("index")),
            _md_code(cand.get("config_sha256")),
            *(_md_scalar((cand.get("config") or {}).get(f)) for f in axes),
            _md_int((cand.get("aggregate") or {}).get("total_tp")),
            _md_int((cand.get("aggregate") or {}).get("total_fp")),
            _md_int((cand.get("aggregate") or {}).get("total_fn")),
            _md_float((cand.get("aggregate") or {}).get("mean_f1")),
            _md_float((cand.get("aggregate") or {}).get("min_f1")),
            _md_float((cand.get("aggregate") or {}).get("min_coverage")),
            _md_float((cand.get("aggregate") or {}).get("max_false_alarms_per_valid_hour"), 2),
            _md_float((cand.get("aggregate") or {}).get("mean_detected_latency_seconds"), 3, " s"),
        )
        for rank, cand in enumerate(selected, start=1)
    ]
    table_block = (
        _markdown_table(headers, table_rows, ("r", "l", "r", "l", *("r" for _ in headers[4:])))
        if table_rows
        else "No sweep candidates recorded."
    )
    return "\n".join(
        [
            f"# Top-{top_k} Sweep Candidates ({scope})",
            "",
            "## Scope and Provenance",
            "",
            _markdown_table(("Field", "Value"), provenance, ("l", "l")),
            "",
            "## Ranked Candidates",
            "",
            table_block,
            "",
            (
                "Ranking order: mean_f1 desc, min_f1 desc, min_coverage desc, "
                "max_false_alarms_per_valid_hour asc, mean_detected_latency_seconds asc, "
                "candidate_id asc."
            ),
            "",
        ]
    )


def sweep_csv_rows(
    data: Mapping[str, Any],
    *,
    top_k: int = 5,
    min_coverage: float | None = None,
    source_sha256: str | None = None,
) -> tuple[tuple[str, ...], list[dict[str, str]]]:
    """Build deterministic CSV fields and rows for top-K validation sweep candidates."""
    selected, axes, scope, _ = _select_top_sweep_candidates(
        data, top_k=top_k, min_coverage=min_coverage
    )
    agg_keys = (
        "total_tp",
        "total_fp",
        "total_fn",
        "mean_f1",
        "min_f1",
        "min_coverage",
        "max_false_alarms_per_valid_hour",
        "mean_detected_latency_seconds",
    )
    fields = (
        "rank",
        "candidate_id",
        "index",
        "config_sha256",
        *(f"config_{f}" for f in axes),
        *agg_keys,
        "partition",
        "partition_scope",
        "plan_sha256",
        "sweep_sha256",
        "source_sha256",
    )
    rows = []
    for rank, cand in enumerate(selected, start=1):
        cfg, agg = cand.get("config") or {}, cand.get("aggregate") or {}
        rows.append(
            {
                "rank": str(rank),
                "candidate_id": _csv_val(cand.get("candidate_id")),
                "index": _csv_val(cand.get("index")),
                "config_sha256": _csv_val(cand.get("config_sha256")),
                **{f"config_{f}": _csv_val(cfg.get(f)) for f in axes},
                **{k: _csv_val(agg.get(k)) for k in agg_keys},
                "partition": _csv_val(data.get("partition")),
                "partition_scope": scope,
                "plan_sha256": _csv_val(data.get("plan_sha256")),
                "sweep_sha256": _csv_val(data.get("sweep_sha256")),
                "source_sha256": _csv_val(source_sha256),
            }
        )
    return fields, rows


def export_cew_metrics(
    metrics_path: Path, output_dir: Path, *, overwrite: bool = False
) -> tuple[Path, Path]:
    """Export CEW held-out metrics JSON to Markdown and CSV files."""
    written = export_report_tables(
        output_dir=output_dir, cew_metrics_path=metrics_path, overwrite=overwrite
    )
    return written[0], written[1]


def export_comparison(
    comparison_path: Path, output_dir: Path, *, overwrite: bool = False
) -> tuple[Path, Path]:
    """Export A/B/C comparison JSON to Markdown and CSV files."""
    written = export_report_tables(
        output_dir=output_dir, comparison_path=comparison_path, overwrite=overwrite
    )
    return written[0], written[1]


def export_sweep(
    sweep_path: Path,
    output_dir: Path,
    *,
    top_k: int = 5,
    min_coverage: float | None = None,
    overwrite: bool = False,
) -> tuple[Path, Path]:
    """Export top-K sweep candidates from a sweep JSON to Markdown and CSV files."""
    written = export_report_tables(
        output_dir=output_dir,
        sweep_path=sweep_path,
        top_k=top_k,
        min_coverage=min_coverage,
        overwrite=overwrite,
    )
    return written[0], written[1]


def export_report_tables(
    *,
    output_dir: Path,
    cew_metrics_path: Path | None = None,
    comparison_path: Path | None = None,
    sweep_path: Path | None = None,
    top_k: int = 5,
    min_coverage: float | None = None,
    overwrite: bool = False,
) -> list[Path]:
    """Export all requested experiment JSON artifacts to Markdown and CSV tables."""
    if cew_metrics_path is None and comparison_path is None and sweep_path is None:
        raise ValueError(
            "At least one input JSON (--cew-metrics, --comparison, or --sweep) is required"
        )
    if top_k <= 0:
        raise ValueError("top_k must be positive")
    _validate_min_coverage(min_coverage)

    specs = [
        (
            cew_metrics_path,
            "cew_classification_summary",
            format_cew_markdown,
            cew_csv_rows,
        ),
        (comparison_path, "abc_comparison", format_comparison_markdown, comparison_csv_rows),
        (
            sweep_path,
            "sweep_top_k",
            lambda d, *, source_sha256: format_sweep_markdown(
                d, top_k=top_k, min_coverage=min_coverage, source_sha256=source_sha256
            ),
            lambda d, *, source_sha256: sweep_csv_rows(
                d, top_k=top_k, min_coverage=min_coverage, source_sha256=source_sha256
            ),
        ),
    ]
    planned: list[tuple[Path, str, Path, tuple[str, ...], list[dict[str, str]]]] = []
    for src_path, stem, fmt_md, fmt_csv in specs:
        if src_path is None:
            continue
        data, sha = _load_json_with_sha256(src_path)
        fields, rows = fmt_csv(data, source_sha256=sha)
        planned.append(
            (
                output_dir / f"{stem}.md",
                fmt_md(data, source_sha256=sha),
                output_dir / f"{stem}.csv",
                fields,
                rows,
            )
        )

    if not overwrite:
        for md_path, _, csv_path, _, _ in planned:
            for dest in (md_path, csv_path):
                if dest.exists():
                    raise FileExistsError(
                        f"Output file already exists: {dest}. Pass --overwrite to replace it."
                    )

    written: list[Path] = []
    for md_path, markdown, csv_path, fields, rows in planned:
        md_path.parent.mkdir(parents=True, exist_ok=True)
        with md_path.open("w" if overwrite else "x", encoding="utf-8", newline="\n") as dest:
            dest.write(markdown)
        write_csv_rows(csv_path, fields, rows, overwrite=overwrite)
        written.extend((md_path, csv_path))
    return written


def _reject_non_finite(token: str) -> Any:
    raise ValueError(f"Non-finite JSON constant in input: {token}")


def _load_json_with_sha256(path: Path) -> tuple[dict[str, Any], str]:
    if not path.is_file():
        raise FileNotFoundError(f"Input JSON file does not exist: {path}")
    data = json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_non_finite)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return data, file_sha256(path)


def _validate_min_coverage(min_coverage: float | None) -> float | None:
    if min_coverage is None:
        return None
    limit = finite_float(min_coverage)
    if limit is None or not 0.0 <= limit <= 1.0:
        raise ValueError("min_coverage must be finite and in [0, 1]")
    return limit


def _parse_cew_metrics(
    data: Mapping[str, Any],
) -> tuple[Mapping[str, Any], list[str], Mapping[str, Any], list[list[Any]]]:
    metrics = data.get("metrics")
    if not isinstance(metrics, Mapping) or not isinstance(metrics.get("per_class"), Mapping):
        raise ValueError("Invalid CEW metrics JSON: missing 'metrics.per_class'")
    per_class = metrics["per_class"]
    raw_classes = metrics.get("classes")
    classes = (
        [str(item) for item in raw_classes]
        if isinstance(raw_classes, list) and raw_classes
        else sorted(str(key) for key in per_class)
    )
    raw_matrix = metrics.get("confusion_matrix")
    return metrics, classes, per_class, raw_matrix if isinstance(raw_matrix, list) else []


def _parse_comparison(
    data: Mapping[str, Any],
) -> tuple[list[tuple[str, Mapping[str, Any]]], str]:
    raw_methods = data.get("methods")
    if not isinstance(raw_methods, Mapping) or not raw_methods:
        raise ValueError("Invalid comparison JSON: missing non-empty 'methods' mapping")
    scope = partition_scope_label(data.get("partition"))
    ordered_ids = [k for k in METHOD_ORDER if k in raw_methods] + sorted(
        k for k in raw_methods if k not in METHOD_ORDER
    )
    methods = []
    for key in ordered_ids:
        entry = raw_methods[key]
        if not isinstance(entry, Mapping):
            raise ValueError(f"Invalid comparison method entry for '{key}'")
        methods.append((key, entry))
    return methods, scope


def _select_top_sweep_candidates(
    data: Mapping[str, Any], *, top_k: int, min_coverage: float | None = None
) -> tuple[list[Mapping[str, Any]], tuple[str, ...], str, float | None]:
    if top_k <= 0:
        raise ValueError("top_k must be positive")
    cov_limit = _validate_min_coverage(min_coverage)
    raw_candidates = data.get("candidates")
    if not isinstance(raw_candidates, list):
        raise ValueError("Invalid sweep JSON: missing 'candidates' list")
    scope = partition_scope_label(data.get("partition"))
    axes_raw = (data.get("search_space") or {}).get("axes")
    axes = [
        str(axis["field"])
        for axis in (axes_raw if isinstance(axes_raw, list) else [])
        if isinstance(axis, Mapping) and axis.get("field")
    ]
    candidates = [item for item in raw_candidates if isinstance(item, Mapping)]
    if cov_limit is not None:
        candidates = [
            item
            for item in candidates
            if (cov := finite_float((item.get("aggregate") or {}).get("min_coverage"))) is not None
            and cov >= cov_limit
        ]
    return sorted(candidates, key=_sweep_rank_key)[:top_k], tuple(axes), scope, cov_limit


def _sweep_rank_key(candidate: Mapping[str, Any]) -> tuple:
    agg = candidate.get("aggregate") or {}
    mean_f1 = finite_float(agg.get("mean_f1"))
    min_f1 = finite_float(agg.get("min_f1"))
    min_cov = finite_float(agg.get("min_coverage"))
    max_fa = finite_float(agg.get("max_false_alarms_per_valid_hour"))
    mean_lat = finite_float(agg.get("mean_detected_latency_seconds"))
    index_val = candidate.get("index")
    return (
        -(mean_f1 if mean_f1 is not None else -1.0),
        -(min_f1 if min_f1 is not None else -1.0),
        -(min_cov if min_cov is not None else -1.0),
        max_fa if max_fa is not None else float("inf"),
        mean_lat if mean_lat is not None else float("inf"),
        str(candidate.get("candidate_id") or ""),
        index_val if isinstance(index_val, int) else 0,
    )


def _md_float(value: Any, decimals: int = 4, suffix: str = "") -> str:
    number = finite_float(value)
    return "N/A" if number is None else f"{number:.{decimals}f}{suffix}"


def _md_int(value: Any) -> str:
    if value is None or isinstance(value, bool):
        return "N/A"
    try:
        return str(int(value))
    except (TypeError, ValueError):
        return "N/A"


def _md_str(value: Any) -> str:
    return "N/A" if value is None or value == "" else str(value)


def _md_code(value: Any) -> str:
    return "N/A" if value is None or value == "" else f"`{value}`"


def _md_scalar(value: Any) -> str:
    if value is None:
        return "N/A"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    number = finite_float(value)
    return f"{number:g}" if number is not None else str(value)


def _csv_val(value: Any) -> str:
    if value is None:
        return ""
    return ("true" if value else "false") if isinstance(value, bool) else str(value)


def _markdown_table(
    headers: Sequence[str], rows: Sequence[Sequence[str]], alignments: Sequence[str]
) -> str:
    align_tokens = {"l": "---", "r": "---:", "c": ":---:"}
    lines = [
        "| " + " | ".join(_escape_md(c) for c in headers) + " |",
        "| " + " | ".join(align_tokens[a] for a in alignments) + " |",
        *("| " + " | ".join(_escape_md(c) for c in row) + " |" for row in rows),
    ]
    return "\n".join(lines)


def _escape_md(cell: Any) -> str:
    return str(cell).replace("|", "\\|").replace("\n", " ")
