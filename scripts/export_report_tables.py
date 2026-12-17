"""Export deterministic Markdown and CSV report tables from saved JSON results."""

import argparse
import json
from pathlib import Path
from typing import Sequence

from drowsyalert.experiments.export import export_report_tables


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cew-metrics",
        type=Path,
        help="Path to CEW held-out classification metrics.json",
    )
    parser.add_argument(
        "--comparison",
        type=Path,
        help="Path to video A/B/C comparison.json",
    )
    parser.add_argument(
        "--sweep",
        type=Path,
        help="Optional path to validation sweep result JSON",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of ranked sweep candidates to export (default: 5)",
    )
    parser.add_argument(
        "--min-coverage",
        type=float,
        help="Optional minimum aggregate min_coverage filter in [0, 1] for sweep ranking",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Directory where generated Markdown and CSV files will be written",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing exported report files if present",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.cew_metrics is None and args.comparison is None and args.sweep is None:
        parser.error(
            "At least one of --cew-metrics, --comparison, or --sweep must be provided"
        )
    try:
        written = export_report_tables(
            output_dir=args.output_dir,
            cew_metrics_path=args.cew_metrics,
            comparison_path=args.comparison,
            sweep_path=args.sweep,
            top_k=args.top_k,
            min_coverage=args.min_coverage,
            overwrite=args.overwrite,
        )
    except (ValueError, FileExistsError, FileNotFoundError, OSError) as error:
        parser.error(str(error))
    print(
        json.dumps(
            {
                "output_dir": str(args.output_dir),
                "files": [str(path) for path in written],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
