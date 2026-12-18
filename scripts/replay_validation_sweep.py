"""Replay stored validation observations over a bounded configuration sweep."""

import argparse
import json
from pathlib import Path

from drowsyalert.experiments.annotations import load_annotations_csv
from drowsyalert.experiments.batch import load_batch_plan
from drowsyalert.experiments.evaluation import EvaluationProtocol
from drowsyalert.experiments.replay import (
    DEFAULT_MAX_CANDIDATES,
    parse_sweep_axis,
    run_validation_sweep,
    write_sweep_result,
)
from drowsyalert.utils.config import load_config


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--output-root", type=Path)
    parser.add_argument("--annotations", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--base-config", type=Path)
    parser.add_argument(
        "--axis",
        action="append",
        help="Optional sweep axis override as field=v1,v2,... (repeatable).",
    )
    parser.add_argument("--max-candidates", type=int, default=DEFAULT_MAX_CANDIDATES)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--early-tolerance", type=float, required=True)
    parser.add_argument("--late-tolerance", type=float, required=True)
    parser.add_argument("--bin-seconds", type=float, required=True)
    parser.add_argument("--positive-fraction", type=float, required=True)
    parser.add_argument("--reference-label", action="append", required=True)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        plan = load_batch_plan(args.plan)
        output_root = args.output_root or args.plan.parent
        base_config = load_config(args.base_config) if args.base_config else None
        axes = tuple(parse_sweep_axis(spec) for spec in args.axis) if args.axis else None
        protocol = EvaluationProtocol(
            early_tolerance=args.early_tolerance,
            late_tolerance=args.late_tolerance,
            bin_seconds=args.bin_seconds,
            positive_fraction=args.positive_fraction,
            reference_labels=frozenset(args.reference_label),
        )
        result = run_validation_sweep(
            plan,
            output_root=output_root,
            annotations=load_annotations_csv(args.annotations),
            protocol=protocol,
            base_config=base_config,
            axes=axes,
            max_candidates=args.max_candidates,
            workers=args.workers,
        )
        write_sweep_result(args.output, result)
    except (ValueError, FileExistsError, FileNotFoundError, OSError) as error:
        parser.error(str(error))
    print(
        json.dumps(
            {
                "candidates": len(result["candidates"]),
                "sweep_sha256": result["sweep_sha256"],
                "output": str(args.output),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
