import csv
import json
from pathlib import Path

import pytest

from drowsyalert.experiments.export import (
    cew_csv_rows,
    comparison_csv_rows,
    export_cew_metrics,
    export_comparison,
    export_report_tables,
    export_sweep,
    format_cew_markdown,
    format_comparison_markdown,
    format_sweep_markdown,
    sweep_csv_rows,
)
from drowsyalert.utils.files import file_sha256, write_json
from scripts.export_report_tables import main as cli_main


def _sample_cew_metrics() -> dict:
    return {
        "schema_version": 1,
        "protocol": "frozen checkpoint; held-out test split; aggregate metrics only",
        "checkpoint_sha256": "1" * 64,
        "manifest_sha256": "2" * 64,
        "selected_by": "validation_macro_f1",
        "selected_epoch": 34,
        "decision_rule": "closed_probability >= 0.5",
        "device": "cpu",
        "accuracy_target": {"threshold": 0.9, "met": True},
        "metrics": {
            "images": 728,
            "accuracy": 0.907967032967033,
            "macro_f1": 0.9079043017391617,
            "confusion_matrix": [[340, 36], [31, 321]],
            "classes": ["open", "closed"],
            "per_class": {
                "open": {
                    "precision": 0.9164420485175202,
                    "recall": 0.9042553191489362,
                    "f1": 0.9103078982597055,
                    "support": 376,
                },
                "closed": {
                    "precision": 0.8991596638655462,
                    "recall": 0.9119318181818182,
                    "f1": 0.9055007052186178,
                    "support": 352,
                },
            },
        },
    }


def _sample_method_summary(
    method_id: str,
    *,
    tp: int | None = 5,
    fp: int | None = 28,
    fn: int | None = 14,
    precision: float | None = 0.1515,
    recall: float | None = 0.2632,
    f1: float | None = 0.1923,
    fa_per_hour: float | None = 170.28,
    mean_latency: float | None = 2.904,
    median_latency: float | None = 2.48,
    system_accuracy: float | None = 0.286,
    observed_only_accuracy: float | None = 0.4515,
    coverage: float | None = 0.6299,
    mean_processing_ms: float | None = 34.73,
) -> dict:
    return {
        "method_id": method_id,
        "clips": 12,
        "reference_events": 19,
        "alert_episodes": 33,
        "event_metrics": {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "false_alarms_per_valid_hour": fa_per_hour,
            "valid_observed_hours": 0.1644,
        },
        "latency": {
            "detected_events": 5 if mean_latency is not None else 0,
            "missed_events": 14,
            "mean_seconds": mean_latency,
            "median_seconds": median_latency,
        },
        "coverage": {
            "coverage": coverage,
            "valid_seconds": 591.96,
            "eligible_seconds": 939.72,
        },
        "system_accuracy": {
            "accuracy": system_accuracy,
            "observed_only_accuracy": observed_only_accuracy,
        },
        "processing": {
            "frames": 23493,
            "mean_processing_ms": mean_processing_ms,
        },
    }


def _sample_comparison(*, partition: str = "validation") -> dict:
    return {
        "plan_sha256": "3" * 64,
        "dataset_id": "nitymed-hdtv720",
        "split_id": "nitymed-balanced-38-v1.1",
        "partition": partition,
        "clip_ids": [f"clip-{index:02d}" for index in range(12)],
        "methods": {
            "C": _sample_method_summary("C", system_accuracy=0.286, mean_processing_ms=28.45),
            "A": _sample_method_summary("A", system_accuracy=0.286, mean_processing_ms=34.73),
            "B": _sample_method_summary("B", system_accuracy=0.2701, mean_processing_ms=32.97),
        },
    }


def _sample_sweep() -> dict:
    return {
        "schema_version": 1,
        "partition": "validation",
        "plan_sha256": "4" * 64,
        "dataset_id": "nitymed-hdtv720",
        "split_id": "nitymed-balanced-38-v1.1",
        "code_revision": "abc1234",
        "annotations_sha256": "5" * 64,
        "base_config_sha256": "6" * 64,
        "sweep_sha256": "7" * 64,
        "search_space": {
            "axes": [
                {"field": "window_seconds", "values": [20.0, 30.0]},
                {"field": "min_coverage", "values": [0.5, 0.8]},
                {"field": "perclos_threshold", "values": [0.1, 0.2]},
            ],
            "max_candidates": 10,
            "generated_candidates": 4,
        },
        "candidates": [
            {
                "index": 1,
                "candidate_id": "cfg-low",
                "config_sha256": "a" * 64,
                "config": {
                    "window_seconds": 30.0,
                    "min_coverage": 0.8,
                    "perclos_threshold": 0.2,
                },
                "aggregate": {
                    "total_tp": 6,
                    "total_fp": 30,
                    "total_fn": 13,
                    "mean_f1": 0.22,
                    "min_f1": 0.2,
                    "min_coverage": 0.75,
                    "max_false_alarms_per_valid_hour": 140.0,
                    "mean_detected_latency_seconds": 2.8,
                },
            },
            {
                "index": 2,
                "candidate_id": "cfg-none",
                "config_sha256": "b" * 64,
                "config": {
                    "window_seconds": 30.0,
                    "min_coverage": 0.8,
                    "perclos_threshold": 0.1,
                },
                "aggregate": {
                    "total_tp": 0,
                    "total_fp": 0,
                    "total_fn": 19,
                    "mean_f1": None,
                    "min_f1": None,
                    "min_coverage": 0.5,
                    "max_false_alarms_per_valid_hour": None,
                    "mean_detected_latency_seconds": None,
                },
            },
            {
                "index": 3,
                "candidate_id": "cfg-best",
                "config_sha256": "c" * 64,
                "config": {
                    "window_seconds": 20.0,
                    "min_coverage": 0.5,
                    "perclos_threshold": 0.1,
                },
                "aggregate": {
                    "total_tp": 12,
                    "total_fp": 18,
                    "total_fn": 7,
                    "mean_f1": 0.48,
                    "min_f1": 0.45,
                    "min_coverage": 0.88,
                    "max_false_alarms_per_valid_hour": 65.5,
                    "mean_detected_latency_seconds": 1.75,
                },
            },
            {
                "index": 4,
                "candidate_id": "cfg-second",
                "config_sha256": "d" * 64,
                "config": {
                    "window_seconds": 20.0,
                    "min_coverage": 0.8,
                    "perclos_threshold": 0.2,
                },
                "aggregate": {
                    "total_tp": 10,
                    "total_fp": 20,
                    "total_fn": 9,
                    "mean_f1": 0.41,
                    "min_f1": 0.4,
                    "min_coverage": 0.85,
                    "max_false_alarms_per_valid_hour": 80.0,
                    "mean_detected_latency_seconds": 2.1,
                },
            },
        ],
    }


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def test_cew_export_markdown_and_csv(tmp_path: Path) -> None:
    metrics_path = tmp_path / "metrics.json"
    write_json(metrics_path, _sample_cew_metrics())
    expected_sha = file_sha256(metrics_path)

    out_dir = tmp_path / "out"
    md_path, csv_path = export_cew_metrics(metrics_path, out_dir)

    md_text = md_path.read_text(encoding="utf-8")
    assert "728" in md_text
    assert "0.9080" in md_text
    assert "0.9079" in md_text
    assert "| open | 376 | N/A | N/A | 0.9164 | 0.9043 | 0.9103 |" in md_text
    assert "| closed | 352 | N/A | N/A | 0.8992 | 0.9119 | 0.9055 |" in md_text
    assert "| open | 340 | 36 |" in md_text
    assert "| closed | 31 | 321 |" in md_text
    assert "1" * 64 in md_text
    assert "2" * 64 in md_text
    assert expected_sha in md_text

    rows = _read_csv(csv_path)
    assert len(rows) == 3
    assert rows[0]["row_kind"] == "overall"
    assert rows[0]["images_or_support"] == "728"
    assert rows[0]["source_sha256"] == expected_sha
    assert rows[1]["class_name"] == "open"
    assert rows[1]["pred_open"] == "340"
    assert rows[1]["pred_closed"] == "36"
    assert rows[2]["class_name"] == "closed"
    assert rows[2]["pred_open"] == "31"
    assert rows[2]["pred_closed"] == "321"


@pytest.mark.parametrize(
    "partition, expected_scope",
    [
        ("validation", "validation-only"),
        ("test", "held-out test"),
    ],
)
def test_comparison_export_labels_units_provenance_and_partition_scope(
    tmp_path: Path, partition: str, expected_scope: str
) -> None:
    comparison_path = tmp_path / "comparison.json"
    write_json(comparison_path, _sample_comparison(partition=partition))
    expected_sha = file_sha256(comparison_path)

    out_dir = tmp_path / "out"
    md_path, csv_path = export_comparison(comparison_path, out_dir)
    md_text = md_path.read_text(encoding="utf-8")

    assert f"({expected_scope})" in md_text
    assert "False Alarms (events/valid-h)" in md_text
    assert "Mean Detected Latency (s)" in md_text
    assert "Mean Processing (ms/frame)" in md_text
    assert "A: PERCLOS" in md_text
    assert "B: PERCLOS + yawn" in md_text
    assert "C: PERCLOS + head pose" in md_text
    assert "3" * 64 in md_text
    assert expected_sha in md_text

    rows = _read_csv(csv_path)
    assert [row["method_label"] for row in rows] == [
        "A: PERCLOS",
        "B: PERCLOS + yawn",
        "C: PERCLOS + head pose",
    ]
    assert all(row["partition_scope"] == expected_scope for row in rows)
    assert all(row["plan_sha256"] == "3" * 64 for row in rows)
    assert all(row["source_sha256"] == expected_sha for row in rows)


def test_optional_sweep_topk_export_ranking_and_columns(tmp_path: Path) -> None:
    sweep_path = tmp_path / "sweep.json"
    write_json(sweep_path, _sample_sweep())
    expected_sha = file_sha256(sweep_path)

    out_dir = tmp_path / "out"
    md_path, csv_path = export_sweep(sweep_path, out_dir, top_k=2)

    md_text = md_path.read_text(encoding="utf-8")
    assert "Top-2 Sweep Candidates (validation-only)" in md_text
    assert "window_seconds (s)" in md_text
    assert "perclos_threshold (ratio)" in md_text
    assert "cfg-best" in md_text
    assert "cfg-second" in md_text
    assert "cfg-low" not in md_text
    assert "cfg-none" not in md_text
    assert "7" * 64 in md_text
    assert expected_sha in md_text

    with csv_path.open(newline="", encoding="utf-8") as source:
        header = next(csv.reader(source))
    assert len(header) == len(set(header))

    rows = _read_csv(csv_path)
    assert [row["candidate_id"] for row in rows] == ["cfg-best", "cfg-second"]
    assert [row["rank"] for row in rows] == ["1", "2"]
    assert rows[0]["config_window_seconds"] == "20.0"
    assert rows[0]["config_min_coverage"] == "0.5"
    assert rows[0]["min_coverage"] == "0.88"
    assert rows[0]["config_perclos_threshold"] == "0.1"
    assert rows[0]["partition_scope"] == "validation-only"


def test_none_metrics_render_as_na_in_markdown_and_empty_in_csv(tmp_path: Path) -> None:
    cew_data = _sample_cew_metrics()
    cew_data["selected_epoch"] = None
    cew_data["accuracy_target"] = None
    cew_md = format_cew_markdown(cew_data)
    _, cew_rows = cew_csv_rows(cew_data)
    assert "| Selected epoch | N/A |" in cew_md
    assert "| Accuracy target (ratio) | N/A |" in cew_md
    assert cew_rows[0]["selected_epoch"] == ""

    comp_data = {
        "plan_sha256": "8" * 64,
        "dataset_id": "nitymed-hdtv720",
        "split_id": "empty-split",
        "partition": "validation",
        "clip_ids": ["clip-01"],
        "methods": {
            "A": _sample_method_summary(
                "A",
                tp=0,
                fp=0,
                fn=0,
                precision=None,
                recall=None,
                f1=None,
                fa_per_hour=None,
                mean_latency=None,
                median_latency=None,
                system_accuracy=None,
                observed_only_accuracy=None,
                coverage=None,
                mean_processing_ms=None,
            )
        },
    }
    comp_md = format_comparison_markdown(comp_data)
    _, comp_rows = comparison_csv_rows(comp_data)
    expected_row = (
        "| A: PERCLOS | validation-only | 12 | 19 | 33 | 0 | 0 | 0 | "
        "N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A | N/A |"
    )
    assert expected_row in comp_md
    for key in (
        "precision",
        "recall",
        "f1",
        "false_alarms_per_valid_hour",
        "mean_detected_latency_seconds",
        "median_detected_latency_seconds",
        "system_accuracy",
        "observed_only_accuracy",
        "coverage",
        "mean_processing_ms",
    ):
        assert comp_rows[0][key] == ""

    sweep_data = _sample_sweep()
    sweep_md = format_sweep_markdown(sweep_data, top_k=4)
    _, sweep_rows = sweep_csv_rows(sweep_data, top_k=4)
    assert sweep_rows[-1]["candidate_id"] == "cfg-none"
    assert sweep_rows[-1]["mean_f1"] == ""
    assert sweep_rows[-1]["mean_detected_latency_seconds"] == ""
    assert "cfg-none" in sweep_md
    assert "| 4 | cfg-none | 2 |" in sweep_md
    assert "| N/A | N/A | 0.5000 | N/A | N/A |" in sweep_md


def test_overwrite_refusal_and_allow_overwrite(tmp_path: Path) -> None:
    metrics_path = tmp_path / "metrics.json"
    comparison_path = tmp_path / "comparison.json"
    write_json(metrics_path, _sample_cew_metrics())
    write_json(comparison_path, _sample_comparison())
    out_dir = tmp_path / "out"

    exit_code = cli_main(
        [
            "--cew-metrics",
            str(metrics_path),
            "--output-dir",
            str(out_dir),
        ]
    )
    assert exit_code == 0
    existing_md = out_dir / "cew_classification_summary.md"
    existing_md.write_text("sentinel\n", encoding="utf-8")

    # Refuses overwrite via CLI and leaves untouched, plus avoids partial writes of other files.
    with pytest.raises(SystemExit) as exc_info:
        cli_main(
            [
                "--cew-metrics",
                str(metrics_path),
                "--comparison",
                str(comparison_path),
                "--output-dir",
                str(out_dir),
            ]
        )
    assert exc_info.value.code == 2
    assert existing_md.read_text(encoding="utf-8") == "sentinel\n"
    assert not (out_dir / "abc_comparison.md").exists()

    # Refuses overwrite via Python API.
    with pytest.raises(FileExistsError):
        export_report_tables(
            output_dir=out_dir,
            cew_metrics_path=metrics_path,
            overwrite=False,
        )

    # Succeeds when --overwrite is passed.
    exit_code = cli_main(
        [
            "--cew-metrics",
            str(metrics_path),
            "--comparison",
            str(comparison_path),
            "--output-dir",
            str(out_dir),
            "--overwrite",
        ]
    )
    assert exit_code == 0
    assert "CEW Held-Out Eye Classification Summary" in existing_md.read_text(encoding="utf-8")
    assert (out_dir / "abc_comparison.md").is_file()
    assert (out_dir / "abc_comparison.csv").is_file()


def test_missing_input_validation_and_bad_inputs(tmp_path: Path) -> None:
    out_dir = tmp_path / "out"

    with pytest.raises(SystemExit) as exc_info:
        cli_main(["--output-dir", str(out_dir)])
    assert exc_info.value.code == 2

    with pytest.raises(ValueError, match="At least one input JSON"):
        export_report_tables(output_dir=out_dir)

    metrics_path = tmp_path / "metrics.json"
    write_json(metrics_path, _sample_cew_metrics())

    with pytest.raises(SystemExit) as exc_info:
        cli_main(
            [
                "--cew-metrics",
                str(metrics_path),
                "--top-k",
                "0",
                "--output-dir",
                str(out_dir),
            ]
        )
    assert exc_info.value.code == 2

    with pytest.raises(SystemExit) as exc_info:
        cli_main(
            [
                "--cew-metrics",
                str(tmp_path / "missing.json"),
                "--output-dir",
                str(out_dir),
            ]
        )
    assert exc_info.value.code == 2

    bad_cew = tmp_path / "comparison.json"
    write_json(bad_cew, _sample_comparison())
    with pytest.raises(ValueError, match="Invalid CEW metrics JSON"):
        export_cew_metrics(bad_cew, out_dir)


def test_export_output_is_byte_deterministic_and_cli_prints_manifest(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    metrics_path = tmp_path / "metrics.json"
    comparison_path = tmp_path / "comparison.json"
    sweep_path = tmp_path / "sweep.json"
    write_json(metrics_path, _sample_cew_metrics())
    write_json(comparison_path, _sample_comparison())
    write_json(sweep_path, _sample_sweep())

    out_a = tmp_path / "run_a"
    out_b = tmp_path / "run_b"

    assert (
        cli_main(
            [
                "--cew-metrics",
                str(metrics_path),
                "--comparison",
                str(comparison_path),
                "--sweep",
                str(sweep_path),
                "--top-k",
                "3",
                "--output-dir",
                str(out_a),
            ]
        )
        == 0
    )
    stdout_payload = json.loads(capsys.readouterr().out)
    assert len(stdout_payload["files"]) == 6

    files_b = export_report_tables(
        output_dir=out_b,
        cew_metrics_path=metrics_path,
        comparison_path=comparison_path,
        sweep_path=sweep_path,
        top_k=3,
    )
    assert len(files_b) == 6

    for filename in (
        "cew_classification_summary.md",
        "cew_classification_summary.csv",
        "abc_comparison.md",
        "abc_comparison.csv",
        "sweep_top_k.md",
        "sweep_top_k.csv",
    ):
        assert (out_a / filename).read_bytes() == (out_b / filename).read_bytes()


def test_sweep_min_coverage_filter_matches_selection_rule_and_rejects_bad_bounds(
    tmp_path: Path,
) -> None:
    sweep_data = _sample_sweep()
    sweep_data["candidates"].append(
        {
            "index": 5,
            "candidate_id": "cfg-high-f1-low-cov",
            "config_sha256": "e" * 64,
            "config": {
                "window_seconds": 60.0,
                "min_coverage": 0.5,
                "perclos_threshold": 0.1,
            },
            "aggregate": {
                "total_tp": 18,
                "total_fp": 2,
                "total_fn": 1,
                "mean_f1": 0.90,
                "min_f1": 0.88,
                "min_coverage": 0.50,
                "max_false_alarms_per_valid_hour": 10.0,
                "mean_detected_latency_seconds": 1.0,
            },
        }
    )
    sweep_path = tmp_path / "sweep.json"
    write_json(sweep_path, sweep_data)

    out_dir = tmp_path / "filtered"
    assert (
        cli_main(
            [
                "--sweep",
                str(sweep_path),
                "--min-coverage",
                "0.85",
                "--top-k",
                "2",
                "--output-dir",
                str(out_dir),
            ]
        )
        == 0
    )
    md_text = (out_dir / "sweep_top_k.md").read_text(encoding="utf-8")
    assert "| Min coverage filter (ratio) | >= 0.85 |" in md_text
    assert "cfg-high-f1-low-cov" not in md_text
    rows = _read_csv(out_dir / "sweep_top_k.csv")
    assert [row["candidate_id"] for row in rows] == ["cfg-best", "cfg-second"]

    for bad in ("-0.1", "1.1", "nan"):
        with pytest.raises(SystemExit) as exc_info:
            cli_main(
                [
                    "--sweep",
                    str(sweep_path),
                    "--min-coverage",
                    bad,
                    "--output-dir",
                    str(tmp_path / f"bad-{bad}"),
                ]
            )
        assert exc_info.value.code == 2


def test_exporter_rejects_non_finite_json_constants(tmp_path: Path) -> None:
    bad_json = tmp_path / "bad_metrics.json"
    bad_json.write_text('{"metrics": {"accuracy": NaN, "per_class": {}}}', encoding="utf-8")
    with pytest.raises(ValueError, match="Non-finite JSON"):
        export_cew_metrics(bad_json, tmp_path / "out")
