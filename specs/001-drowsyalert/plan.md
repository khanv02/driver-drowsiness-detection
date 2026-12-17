# Implementation Plan: DrowsyAlert

**Branch**: `phase/7-final-validation-delivery` | **Date**: 2026-10-27 | **Spec**: [spec.md](spec.md)

**Branch policy**: `main` is the clean baseline. Each phase uses `phase/<number>-<slug>`, and each leaf task uses `task/T-###-slug`. Verify, review, and commit leaf changes before merging into the phase branch. Merge to `main` only after the phase gate passes. Never reset shared branches; revert or drop the leaf branch instead.

**Input**: Approved [spec.md](spec.md), Project #12 brief, and verified repository state.

## Summary

Deliver a local single-person webcam and recorded-video research system with two separate eye-state paths: 2D landmark EAR for primary PERCLOS A/B/C comparisons, and a compact CNN (`EyeCNN`) for required eye-image classification and optional secondary ablation. Compute timestamp-weighted PERCLOS, preserve explicit `UNKNOWN` states, and compare `perclos` (A), `perclos-yawn` (B), and `perclos-head-pose` (C) headlessly on the same held-out, temporally labelled clips.

## Technical Context

- **Language**: Python 3.12+ (`>=3.12,<3.15` in `pyproject.toml`; exceeds brief's `>=3.9` floor without claiming 3.9 support).
- **Dependencies**: OpenCV (I/O, crops, UI), MediaPipe Face Landmarker (2D landmarks), NumPy, PyYAML, optional PyTorch (`cnn` extra for `EyeCNN`), and `train` extra (`pillow`, `scikit-learn`, `matplotlib`). Package manager: `uv` + `uv.lock`. No TensorFlow, dlib, database, server, or frontend framework.
- **Storage**: Local YAML configs, CSV manifests/annotations, PyTorch checkpoints, and JSON/CSV run records. Raw media and outputs remain outside Git.
- **Testing**: `pytest` (231 automated tests) + `ruff`. Camera and speaker acceptance (`T-018`) is manual on Windows.
- **Target & Scale**: Single-user local workstation, CPU baseline, one face per frame, 3 comparison methods, 35–45 page report and slides. No binding FPS/latency threshold in the brief; report measured throughput and latency on declared hardware.

### Technology assessment

| Choice | Role in MVP | Trade-off |
|---|---|---|
| Python 3.12 + `uv` | Locked runtime, CLI, and research scripts | 3.9 support dropped to avoid dependency backports |
| OpenCV | Capture, video decode, crops, and overlay UI | Headless video replay avoids OS camera variance |
| MediaPipe Face Landmarker | Pretrained 468-point 2D landmarks in VIDEO/IMAGE mode | Replaces dlib; avoids extra model setup |
| PyTorch (`EyeCNN`) | Compact 3-block CNN behind optional `cnn` extra | Keeps EAR-only installs small; avoids dual DL frameworks |
| YAML + CSV/JSON | Versioned configs, manifests, and SHA-256 run records | No DB/tracking server needed at student-research scale |
| `pytest` + `ruff` | Fast unit/replay checks and lint | Hardware webcam/audio checks stay manual |

## Constitution Check

- **Research-first**: Pass. Landmark PERCLOS drives A/B/C; CNN stays distinct.
- **Simplicity**: Pass. Minimal local modules and shared file helpers; no web/DB layers.
- **Reproducibility**: Pass, gated on T-139, T-158, and T-159 before held-out scoring.
- **Testability/reliability**: Pass. Input, vision, temporal, decision, and UI/audio are decoupled; missing evidence stays `UNKNOWN`.
- **Incremental delivery**: Pass. Landmarks/PERCLOS baseline -> CNN -> live alert -> cues -> controlled evaluation.
- **Privacy**: Pass. Local-only processing, no raw frames in records or Git.
- **Traceability**: Pass. All FR/NFR/DR/RA IDs map to modules, gates, and tests.

## Project Structure

### SDD & Documentation

```text
specs/001-drowsyalert/
├── spec.md              # Approved SRS baseline (FR-001–020, NFR, DR, RA)
├── plan.md              # Architecture, protocol gates, and MVP roadmap
├── decisions.md         # G0 approvals and Protocol v1.1 decisions
├── research.md          # Toolchain and evaluation rationale
├── data-model.md        # Runtime and evaluation record contracts
├── quickstart.md        # Setup, replay, sweep, and hardware checks
├── contracts/cli.md     # Local CLI inputs and outputs
└── tasks.md             # 177 tracked tasks (158 done, 19 open)
```

### Application & Research Code

```text
repository-root/
├── src/drowsyalert/
│   ├── main.py                                  # Thin CLI composition root
│   ├── types.py                                 # Observation, feature, and decision dataclasses
│   ├── detection/face.py                        # MediaPipe Face Landmarker adapter -> FaceObservation
│   ├── features/{geometry,temporal,extra}.py    # EAR/MAR math, TemporalTracker, CueTracker/ExtraTracker
│   ├── models/{dataset,train,eye_cnn,ear}.py    # CEW prep, validation-selected training, EyeCNN, EARBackend
│   ├── pipeline/{source,realtime,decision,alerts}.py # I/O, loop, pure A/B/C rules, Windows audio
│   ├── experiments/
│   │   ├── annotations.py                       # Reference event validation & canonical hash
│   │   ├── annotation_review.py                 # Blind review worklist, draft events, export
│   │   ├── batch.py                             # Comparable resumable A/B/C batch runner
│   │   ├── evaluation.py                        # Event metrics, latency, coverage, 1s-bin accuracy
│   │   ├── eye_classifier.py                    # One-way held-out CNN test evaluation
│   │   ├── metrics.py                           # Pure event matching and bin accuracy math
│   │   ├── records.py                           # Privacy-safe RunRecord and FRAME_FIELDS schema
│   │   ├── replay.py                            # Deterministic offline replay and validation sweeps
│   │   ├── split.py                             # Balanced clip-disjoint NITYMED split builder
│   │   └── video_manifest.py                    # NITYMED inventory and video metadata probe
│   └── utils/{config,files,overlay}.py          # YAML config, shared JSON/CSV/SHA-256 helpers, OpenCV overlay
├── scripts/                                     # Thin CLIs for dataset, manifest, split, review, sweep, batch
├── configs/{config.yaml,evaluation-v1.yaml}     # Live defaults and validation evaluation config
└── tests/                                       # 231 unit, replay, and mocked integration tests
```

## Architecture Overview

```text
Webcam / Video -> FrameSample (index, timestamp, kind)
  -> FaceDetector -> FaceObservation (landmarks, eye_crops, ears, eye_valid)
       ├── EARBackend (primary A/B/C source) ──┐
       └── CNNBackend (separate / ablation)  ──┴─> EyeObservation (OPEN | CLOSED | UNKNOWN)
  -> TemporalTracker (PERCLOS, closed_seconds, coverage, ready)
  -> ExtraTracker / CueTracker (yawn events, relative pitch, head_down_seconds)
  -> DecisionEngine (pure A/B/C rules -> NORMAL | ALERT | UNKNOWN + reason)
       ├── Live: overlay + AlertManager (Windows winsound + cooldown)
       └── Headless: RunRecord JSON / CSV -> offline replay / batch evaluation
```

### Module contracts

| Boundary | Input -> Output | Failure / Unknown rule |
|---|---|---|
| `pipeline.source.VideoSource` | camera/file -> `FrameSample` | Camera failure stops decisions; never reuse stale frames |
| `detection.face.FaceDetector` | frame + time -> `FaceObservation` | 0 or >1 faces, bad geometry, or out-of-frame eyes -> `UNKNOWN`/invalid |
| `features.geometry` | landmarks -> EAR / MAR | Reject non-finite or degenerate widths |
| `models.ear`, `models.eye_cnn` | `FaceObservation` -> `EyeObservation` | Bilateral `CLOSED` only if both valid eyes closed; uncertain/missing -> `UNKNOWN` |
| `features.temporal.TemporalTracker` | strictly increasing time + `EyeState` -> `TemporalFeatures` | Integrate by elapsed `dt <= max_gap`; exclude `UNKNOWN`/gaps; reset closure |
| `features.extra.{CueTracker,ExtraTracker}` | landmarks or stored values -> `ExtraFeatures` | Compute active cue only; gaps/invalid reset continuity; continuous yawn counts once |
| `pipeline.decision.DecisionEngine` | `EyeState` + `TemporalFeatures` + `ExtraFeatures` -> `Decision` | `UNKNOWN` eye or unready window never returns `NORMAL` |
| `experiments.*` | clips + annotations + config -> records + metrics | Headless, silent, no raw frames stored |

## Eye-State and PERCLOS Design

- **Primary research path**: 2D landmark EAR (`EARBackend` / `classify_ear`). `CLOSED` requires both eyes valid and `< ear_threshold`; `OPEN` if at least one valid eye `>= ear_threshold`; otherwise `UNKNOWN`. Label outputs **landmark-derived PERCLOS (EAR proxy)**.
- **CNN path**: `EyeCNN` trained on CEW eye patches (`64x64` BGR->RGB `/255`). Evaluated once on held-out CEW test split (728 images, accuracy `0.907967`, macro F1 `0.907904`). Kept separate from primary landmark A/B/C unless run as a labelled ablation.
- **Temporal integration**: Adjacent valid observations with `dt <= max_gap_seconds` form `[t_i, t_{i+1})` intervals labelled by the earlier state. `PERCLOS = closed_valid_seconds / valid_seconds`. Warm-up requires `valid_seconds >= min_valid_seconds` and `coverage >= min_coverage`.

## Experimental Design

1. **Eye-image dataset (CEW)**: Paired-eye source grouping, exact + perceptual dHash deduplication, train-only augmentation, validation-macro-F1 checkpoint selection, frozen one-shot test evaluation.
2. **Temporal video dataset (NITYMED HDTV720)**: Approved under Protocol `drowsyalert-video-eval-v1.1` (`docs/en/research/evaluation-protocol.md`). Balanced 38-clip split (19 microsleep + 19 yawning: 12 validation, 26 test). Participant mapping is unavailable; disclose possible same-subject overlap across clips.
3. **Controlled A/B/C comparison**: Replay identical held-out clips, annotations, base PERCLOS settings, and 1-to-1 event matching (`-1.0/+2.0`s window).
   - **A (`perclos`)**: Prolonged closure or ready `PERCLOS >= perclos_threshold`.
   - **B (`perclos-yawn`)**: A, plus `PERCLOS >= combined_perclos_threshold` and `yawns >= yawn_count`.
   - **C (`perclos-head-pose`)**: A, plus `PERCLOS >= combined_perclos_threshold` and `head_down_seconds >= head_down_seconds`.
4. **Metrics**: Report eye-image metrics separately from video event precision/recall/F1, false alarms per valid hour, misses (FN), detected-only latency, coverage, and 1-second-bin `system_accuracy` (`UNKNOWN` counted incorrect in primary accuracy).

## Data and Model Strategy

- **Data cards**: [CEW dataset card](../../docs/en/research/dataset-card.md), [NITYMED dataset card](../../docs/en/research/nitymed-dataset-card.md). Keep `data/`, `models/`, and `outputs/` out of Git.
- **Checkpoints**: Save `state_dict`, architecture/class/preprocessing contract, seed, `manifest_sha256`, and `selected_by: validation_macro_f1`. Reject incompatible checkpoints on load.

## Testing Strategy

- **Automated (`pytest` + `ruff`)**: Geometry, temporal intervals/gaps, cue resets, decision truth tables, record schema/non-finite rejection, replay equivalence/sweeps, batch plan guards, event/bin metrics, and mocked CLI/pipeline runs. Keep training and live webcam I/O out of the fast suite.
- **Manual acceptance (`T-018`)**: Verify physical webcam start/stop, visible `NORMAL`/`ALERT`/`UNKNOWN` states, Windows audio/cooldown/`--mute`, and record hardware specs.

## Incremental Implementation Strategy

| Phase | Gate | Status | Key verification |
|---|---|---|---|
| 1. Foundation | G1 | Complete | Config/layout/privacy rules & `.gitignore` check |
| 2. Landmark + PERCLOS baseline | G2 | Complete | Geometry/temporal unit tests + headless replay |
| 3. CNN eye classifier | G3 | Complete | CEW disjoint split + frozen test (`0.907967` acc) |
| 4. Live alert demo | G4 | Code done; **T-018 hardware pending** | Mocked pipeline tests pass; physical camera/speaker check open |
| 5. Yawn + head-pose + records | G5 | Complete | Cue/decision/record tests pass |
| 6. Experimental evaluation | G6 | **In progress** | Validation baseline & replay sweep done; T-139, T-158, T-159, T-148, T-149 open |
| 7. Final delivery | G7 | Preparation only | Refactor (T-172) done; blocked on G6 for T-165–T-171 |

## Risks and Trade-offs

| Risk | Mitigation / Gate |
|---|---|
| Missing NITYMED subject IDs | Clip-disjoint split + mandatory overlap disclaimer in report |
| 30s warm-up drops short-clip coverage | Sweep shorter warm-up (`window_seconds`, `min_valid_seconds`) on validation only (T-157/T-158) |
| Fixed EAR / pose baseline drifts across drivers | Document as research limitation; keep per-driver calibration post-MVP |
| Unverified physical webcam/audio | Complete T-018 on target Windows machine before demo/defense |
| False negatives taken as safety guarantee | Prominent prototype disclaimer in README, overlay, and report |

## Decisions, Open Evidence, and Plan Gates

1. **Datasets & protocol approved**: CEW (eye images) + NITYMED HDTV720 under Protocol v1.1 (`docs/en/research/evaluation-protocol.md`). No volunteer recording authorized.
2. **Completed software work**: Phases 1–3 and 5 software gates pass; offline replay sweep (`T-157`) and cross-cutting code consolidation (`T-172`) are implemented and tested.
3. **Open MVP gates**: `T-139` (annotation/manifest validation), `T-158` (freeze validation config), `T-159` (blind review of 26 test clips), `T-148`/`T-149` (pilot + single held-out A/B/C run), `T-018` (manual webcam/audio check), and `T-028`–`T-031` (final audit, docs, report/slides).

## MVP Finish Path & Post-MVP Tech Roadmap

### MVP Finish Path (finish Project #12 first)

Do not rewrite the architecture or add new dependencies before G6/G7 pass. Close the project in four steps:

1. **Validate & freeze on validation (`T-139` -> `T-158`)**: Audit validation annotations/hashes, run `scripts/replay_validation_sweep.py` on the stored 12-clip validation records, and freeze one config using coverage, F1, false alarms/hour, misses, and latency.
2. **Blind test review & pilot (`T-159` -> `T-148`)**: Complete blind annotation of the 26 held-out test clips in small batches without viewing predictions, then verify pipeline integration on validation (`T-148`).
3. **Single held-out A/B/C run (`T-149` / `T-027`)**: Execute `scripts/run_video_evaluation.py` once on the 26 frozen test clips and export raw comparison tables.
4. **Hardware check & delivery (`T-018` + `T-028`–`T-031`)**: Run and log live Windows webcam/audio acceptance (`--camera 0` and `--mute`), rerun tests, complete traceability (`requirement-coverage.md`), and assemble the 35–45 page report and slides.

### Post-MVP Tech Improvements (after graduation/research submission)

1. **Faster CPU CNN inference**: Export `EyeCNN` to ONNX + INT8 quantization via `onnxruntime` so live CNN mode runs smoothly without shipping full PyTorch at runtime.
2. **Short per-driver calibration**: Add a 3–5s neutral-open calibration phase at startup to adapt `ear_threshold` and `head_pose_reference_degrees` to glasses, camera angle, and individual eye shape.
3. **Temporal sequence modeling**: Replace/augment rule-based thresholds with a lightweight temporal classifier (Kalman smoothing or 1D-CNN/GRU over `[EAR_L, EAR_R, MAR, pitch, yaw, roll]` windows).
4. **Subject-independent benchmark & IR evaluation**: Validate on subject-labelled datasets (e.g., DROZY, NTHU-DDD, UTA-RLDD) and test IR/low-light webcam robustness.

## Traceability to SPEC

| SPEC IDs | Plan coverage |
|---|---|
| FR-001–002, FR-017 | `VideoSource` contracts, replay/live timestamps, camera-failure stop |
| FR-003–006 | `FaceDetector`, `EARBackend`, `CNNBackend` (distinct source provenance) |
| FR-007–010 | `TemporalTracker`, `CueTracker`/`ExtraTracker` (blink vs prolonged closure, single-count yawn, relative pitch) |
| FR-011–012, FR-015–016 | `DecisionEngine` A/B/C rules, explicit `UNKNOWN`, single-face enforcement |
| FR-013–014, FR-020 | `overlay.py`, `AlertManager` cooldown/mute isolation |
| FR-018–019, NFR-001–009 | `experiments/*` records, hashes, metrics, prototype notice |
| DR-001–008, RA-001–007 | Dataset cards, split isolation, Protocol v1.1, open gates T-139/T-158/T-159/T-149 |

## Constitution Check (post-design)

All seven principles remain satisfied. The MVP finish path and post-MVP roadmap add zero speculative code or dependencies to the active codebase.

## Complexity Tracking

No constitution violations. Separating `experiments/` from the live `pipeline/` avoids mixing UI/audio side effects into reproducible A/B/C evaluations.
