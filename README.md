# DrowsyAlert

> CNN-based Driver Drowsiness Detection Research Prototype
> **English** | [Tiếng Việt](README.vi.md)

## Overview

DrowsyAlert is a research prototype for exploring signs of driver drowsiness from a local webcam or timestamped video. It tracks eye state via EAR (default) or an optional EyeCNN classifier, computes time-weighted PERCLOS and prolonged closure while preserving `UNKNOWN` when observation is lost, and supports method comparison across `perclos` (A), `perclos-yawn` (B), and `perclos-head-pose` (C).

This is **not** a certified safety device or medical diagnostic tool. On the held-out CEW eye-patch test set (`728` images), EyeCNN achieved `0.907967` Accuracy (`0.907904` macro F1) for static eye-image classification only; that score is not video-based drowsiness performance or evidence of road safety.

## Quickstart

Requires Python 3.12 (`>=3.12,<3.15`) and [uv](https://docs.astral.sh/uv/). Run from the repository root:

```powershell
uv sync
uv run drowsyalert --download-model
uv run drowsyalert --camera 0 --eye-backend ear
```

Optional CNN mode, video replay, and method selection:

```powershell
uv sync --extra cnn
uv run drowsyalert --camera 0 --eye-backend cnn --checkpoint models/checkpoints/eye_cnn.pt
uv run drowsyalert --video path/to/video.mp4 --headless --method perclos-yawn --log outputs/logs/run.csv
```

- **Live states:** `NORMAL` (ready window, below threshold), `ALERT` (sustained closure or PERCLOS/cue rule met), `UNKNOWN` (missing face/eyes, uncertain prediction, bad timestamps, or warm-up — never treated as `NORMAL`).
- **Controls:** Press `Q` or `Esc` to exit; add `--mute` to disable Windows audio without altering decisions.
- **Defaults:** See [`configs/config.yaml`](configs/config.yaml) (unvalidated starting defaults) or `uv run drowsyalert --help`.

## Training & Checks

Obtain CEW manually under its non-commercial research terms and extract it under `data/raw/cew/`. See the [training guide](docs/en/guides/training.md) for the full contract and provenance rules.

```powershell
uv sync --extra train
uv run python scripts/prepare_dataset.py --input data/raw/cew/dataset_B_Eye_Images --output data/processed --dataset-name CEW --source-url "https://parnec.nuaa.edu.cn/_upload/tpl/02/db/731/template731/pages/xtan/ClosedEyeDatabases.html" --group-strategy cew-paired-eyes --seed 42
uv run python scripts/train_model.py --manifest data/processed/manifest.csv --checkpoint models/checkpoints/eye_cnn.pt --output outputs/results/eye_cnn-training
uv run ruff check src scripts demo tests
uv run python -m pytest -p no:cacheprovider -q
```

*(On Windows, run `uv run python -m pytest -p no:cacheprovider` if `uv run pytest` hits a trampoline error.)*

## Project Status

| Phase | Gate | Status | Key Evidence / Remaining Blocker |
|---|---|---|---|
| 1. Foundation | G1 | Complete | Repo layout, config validation, and Git privacy rules verified |
| 2. Landmark & PERCLOS | G2 | Complete | Timestamped video/webcam pipeline, `UNKNOWN` handling, headless replay |
| 3. CNN Eye Classifier | G3 | Complete | CEW held-out (`728` images): **0.907967** Accuracy, **0.907904** macro F1 |
| 4. Real-Time Alert | G4 | Blocked (HW) | Software + 5-frame muted capture pass; live webcam/audio check (`T-018`) blocked by broken laptop camera |
| 5. Research Features | G5 | Complete | Isolated A/B/C cues (`perclos-yawn`, `perclos-head-pose`), JSON/CSV records |
| 6. Video Evaluation | G6 | In progress | Validation sweep (`288` candidates -> [`configs/evaluation-v1.1.yaml`](configs/evaluation-v1.1.yaml)) & 12-clip pilot done; pending owner freeze (`T-158`), 26-clip blind review (`T-159`), manifest check (`T-139`), held-out run (`T-149`) |
| 7. Delivery & Export | G7 | Prep complete | `242` passing tests, Ruff clean, `export_report_tables.py` (`T-170`), traceability (`T-166`); pending post-G6 audit, report, slides |

## Layout & Documentation

```text
configs/                Runtime and evaluation YAML configs
demo/                   Demo entry point (demo/app.py)
docs/                   Bilingual documentation index (en/, vi/)
scripts/                Dataset prep, training, sweep, evaluation, table export
src/drowsyalert/        detection/, features/, models/, pipeline/, experiments/, utils/, assets/
tests/                  Automated unit and integration suite (26 files)
data/, models/, outputs/, specs/   Local gitignored data, weights, results, and Spec Kit artifacts
```

Browse guides, research records, and verification logs from the [documentation index](docs/README.md). Webcam frames are processed locally and are not saved by default; any volunteer collection requires prior ethics approval and consent.

## Team

| Member | Role | Main Responsibilities |
|---|---|---|
| Huỳnh Vĩnh Lợi | Team lead | Research scope, priorities, task tracking, review against brief |
| Cao Thanh Hùng | Secretary | Meeting notes, decisions, documentation and progress logs |
| Phạm Nguyễn Phúc Khang | Developer | Repository, pipeline/demo integration, run configuration |
| Dương Công Khoa | Testing & data lead | Verification, defects, dataset provenance, split leakage checks |
