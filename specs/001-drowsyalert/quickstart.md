# DrowsyAlert Validation Quickstart

Run all commands from the repository root. Data, checkpoints, and outputs stay local outside Git.

## 1. Environment & Checks

```powershell
uv sync
uv run ruff check src scripts demo tests
uv run python -m pytest -p no:cacheprovider -q
uv run drowsyalert --download-model
```

> **Windows note**: Prefer `uv run python -m pytest` if `uv run pytest` hits a trampoline path error. Pass `-p no:cacheprovider` if `.pytest_cache` is read-only.

## 2. Repeatable Recorded-Video Check

Run the same permitted clip twice with identical flags to verify deterministic timestamps, coverage, status/reason, and silent replay:

```powershell
uv run drowsyalert --video <local-video> --headless --log outputs/logs/replay-a.csv
uv run drowsyalert --video <local-video> --headless --log outputs/logs/replay-b.csv
```

## 3. Validation Replay Sweep (Phase 6 — T-157/T-158)

Sweep warm-up and threshold candidates offline over stored validation records without touching test data:

```powershell
uv run python scripts/replay_validation_sweep.py `
  --plan outputs/results/nitymed-validation-v1.1/batch-plan.json `
  --annotations <validation-annotations.csv> `
  --output outputs/results/nitymed-validation-v1.1/sweep.json `
  --early-tolerance 1.0 --late-tolerance 2.0 `
  --bin-seconds 1.0 --positive-fraction 0.5 `
  --reference-label microsleep
```

## 4. Live Webcam & Audio Acceptance (G4 — T-018)

Verify camera start/stop, visible `NORMAL`/`ALERT`/`UNKNOWN` overlays, speaker alert + cooldown, and `--mute`:

```powershell
uv run drowsyalert --camera 0
uv run drowsyalert --camera 0 --mute
```

## 5. Held-Out Evaluation Gates

1. Validate dataset provenance, splits, hashes, and condition tags (`T-139`).
2. Freeze one validation-selected config (`T-158`).
3. Complete blind annotation of the 26 held-out test clips (`T-159`).
4. Run `scripts/run_video_evaluation.py` once on the held-out test split (`T-149`).

See [contracts/cli.md](contracts/cli.md) for CLI flags and [data-model.md](data-model.md) for record schemas.
