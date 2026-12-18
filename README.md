# DrowsyAlert

> CNN-based Driver Drowsiness Detection Research Prototype
> **English** | [Tiếng Việt](README.vi.md)

## Overview

DrowsyAlert is a research prototype for exploring signs of driver drowsiness from a local webcam or timestamped video. It tracks eye state via EAR (default) or an optional EyeCNN classifier, computes time-weighted PERCLOS and prolonged closure while preserving `UNKNOWN` when observation is lost, and supports method comparison across `perclos` (A), `perclos-yawn` (B), `perclos-head-pose` (C), and an experimental adaptive multi-cue `fusion` mode (D; A/B/C remain the frozen held-out comparison methods).

This is **not** a certified safety device or medical diagnostic tool. On the held-out CEW eye-patch test set (`728` images), EyeCNN achieved `0.907967` Accuracy (`0.907904` macro F1) for static eye-image classification only. On the 26-clip held-out NITYMED test set under Protocol v1.2 (`ai_visual_blind_review`, clip-disjoint), primary 1-second system Accuracy was `0.7476` (A), `0.7209` (B), and `0.7472` (C) at `0.8525` coverage — below the `>= 0.90` video target.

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
- **Controls:** Press `Q` or `Esc` to exit; press `R` to reset active alerts and recalibrate baselines in live view (live alerts also auto-recover to `NORMAL` after 2 s of continuous open eyes without head-down); add `--mute` to disable Windows audio without altering decisions.
- **Configs:** See [`configs/config.yaml`](configs/config.yaml) (starting defaults) and [`configs/evaluation-v1.1.yaml`](configs/evaluation-v1.1.yaml) (frozen NITYMED `T-158` config).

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
| 6. Video Evaluation | G6 | Complete (v1.2) | Frozen [`configs/evaluation-v1.1.yaml`](configs/evaluation-v1.1.yaml) (`T-158`), AI-blind test review (`T-159`/`T-139`), held-out A/B/C (`T-149`: `0.7476` A / `0.7209` B / `0.7472` C sysAcc; [report](docs/en/research/heldout-evaluation-v1.2.md)) |
| 7. Delivery & Export | G7 | In progress | `258` tests, Ruff, `uv build` (`T-165`), traceability (`T-167`), docs (`T-168`–`T-171`), and `report-tables-v1.2/` complete; pending 35–45p report & slides (`T-031`) |

## Layout & Documentation

```text
configs/                Runtime and frozen evaluation YAML configs
demo/                   Demo entry point (demo/app.py)
docs/                   Bilingual documentation index (en/, vi/)
scripts/                Dataset prep, training, sweep, evaluation, table export
src/drowsyalert/        detection/, features/, models/, pipeline/, experiments/, utils/, assets/
tests/                  Automated unit and integration suite (27 files, 258 tests)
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
