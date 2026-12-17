# NITYMED validation evaluation v1.1

Date: 2026-10-26 (updated with Phase 6 validation sweep and pilot)  
Status: validation-only candidate selected (`configs/evaluation-v1.1.yaml`, pending user review/freeze for T-158); **not** a held-out test claim

## Scope, manifest audit (T-139), and identities

An audit of `data/processed/nitymed/` confirms strict partition separation between the 12 reviewed validation clips and the 26 held-out test clips:

- `video-manifest.csv` (126 clips, SHA-256 `a041337820fdf8956888667ecbc194fe3907081148062bd8ae9763c6b7883747`): contains all 38 selected split clips with 0 SHA-256 mismatches.
- `evaluation-split-v1.1.csv` (38 rows, SHA-256 `13f0133e0b729a1b45fb480dab32cccea64aabe37154f130005e5ed15ddcf65e`): 12 `validation` clips and 26 `test` clips, completely disjoint (0 overlap).
- `validation-worklist-v1.1.csv` (12 rows, SHA-256 `f0de455c376b09bec6dd5585208ec8cafbbf002f93ce390248cb8738a149891b`): matches the 12 `validation` clips exactly; all 12 have `review_status = reviewed`, totaling `939.72 s` (`23,493` frames per method).
- `evaluation-worklist-v1.1.csv` (38 rows, SHA-256 `3dbf0b80eadb6bdfc3c3eb51ede0ac7b63a72942948b53699bb8618975e04378`): 12 `validation` rows are `reviewed` and 26 `test` rows remain `pending` (untouched for T-159).
- `validation-annotations-v1.1.csv` (37 rows, SHA-256 `c27d4c01b0b37fba8b58bae7893241c94222e7c4c908c06ef241beebb5d74f21`): `19 microsleep` and `18 yawn` intervals across 11 validation clips (`P1043106_720` was reviewed with 0 events); all rows carry `split = validation` with 0 overlap against test clips.

| Artifact | SHA-256 |
|---|---|
| `configs/evaluation-v1.yaml` (baseline) | `4e8d7a5b586f9a90d730d06371b14ec937e61d06ee5e835e755dc90be402f5d3` |
| `configs/evaluation-v1.1.yaml` (candidate file) | `a8e05ef6f754927d5d7f1d837528bdd52f7158b2681fe48d8de2355b58853e44` |
| Canonical config (`cfg-fdfceb765c2df9b0`) | `fdfceb765c2df9b05e18ef52d91260998dad9cc3f07de628a27c468c1f11c901` |
| Validation worklist | `f0de455c376b09bec6dd5585208ec8cafbbf002f93ce390248cb8738a149891b` |
| Validation annotations | `c27d4c01b0b37fba8b58bae7893241c94222e7c4c908c06ef241beebb5d74f21` |
| Batch plan (`batch-plan.json`) | `0404c1dae4dff6773480d24b0b1b27990ec01bfc5efd24f59b25543bd8f07da0` |
| Plan identity (`plan_sha256`) | `9b95149bb468afd478c29859744649992dcaec5e6f695684a554a3660bb6c82f` |
| Baseline comparison (`comparison.json`) | `d0d02d8596e03e5d77555a34be2501511d02d10fda672de391eac6f9cd8778e7` |
| Replay sweep (`sweep-v1.1.json`, file) | `fc518e1041af61abfa091df1aa5557f7cb97a3cd11847b425f777864c0bc3f6b` |
| Replay sweep (`sweep_sha256`, canonical) | `ea0f4d8e1cd2e25bcd42a6a2f0dc3f3b92b4c17d7b0ee1287b3bcac40284892c` |
| Pilot verification (`pilot-v1.1-comparison.json`, file) | `0d8c88c4cef65b1f30effda6b9b74e4cf4168c6d4e35c761c83ab47d8e1cfe4f` |

The ignored machine-readable outputs live under `outputs/results/nitymed-validation-v1.1/`. The baseline batch used commit `c6d89884bfc3828d15a9951112d8735867a3339a`, seed 42, Protocol `drowsyalert-video-eval-v1.1` (`early_tolerance=1.0 s`, `late_tolerance=2.0 s`, `bin_seconds=1.0 s`, `positive_fraction=0.5`, `reference_label=microsleep`), and `configs/evaluation-v1.yaml`.

## Baseline results (`configs/evaluation-v1.yaml`)

There were 19 reviewed primary microsleep events across 939.72 eligible seconds.

| Method | TP | FP | FN | Precision | Recall | F1 | Primary system accuracy | Observation coverage | Mean detected latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2860 | 0.6299 | 2.904 s |
| B: PERCLOS + yawn | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2701 | 0.6299 | 2.904 s |
| C: PERCLOS + head pose | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2860 | 0.6299 | 2.904 s |

Each method processed 23,493 frames. Five of 19 reference events were matched; 14 were missed. The false-alarm rate was 170.28 per valid observed hour, and 335.24 of 347.76 unknown seconds came from the 30-second minimum-valid warm-up.

## Offline validation replay sweep (T-158)

`sweep-v1.1.json` evaluated all 288 valid configurations in the bounded validation search space (`window_seconds` in `{20, 30, 60}`, `min_valid_seconds` in `{10, 20, 30}` with `min_valid_seconds <= window_seconds`, `min_coverage` in `{0.5, 0.8}`, `perclos_threshold` in `{0.10, 0.15, 0.20}`, `closed_seconds` in `{1.5, 2.0}`, `ear_threshold` in `{0.18, 0.21, 0.24}`) over the stored validation observations only.

Selection filter and ranking rule:
1. Require `aggregate.min_coverage >= 0.85` (108 of 288 candidates pass; max achieved `min_coverage` is `0.8612`, so no fallback was needed).
2. Maximize `aggregate.mean_f1`.
3. Tie-break by lowest `aggregate.max_false_alarms_per_valid_hour`, then lowest `aggregate.mean_detected_latency_seconds`.

### Top-5 validation candidates (`min_coverage >= 0.85`)

| Rank | Candidate ID | Params (`win / min_val / min_cov / perclos / closed / ear`) | Min coverage | Mean F1 | Max FA / valid hr | Mean latency | Total TP / FP / FN (A+B+C) | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---|
| 1 | `cfg-fdfceb765c2df9b0` | `60 / 10 / 0.5 / 0.20 / 1.5 / 0.18` | 0.8602 | 0.1658 | 164.79 | 1.608 s | `15 / 109 / 42` | `fdfceb765c2df9b05e18ef52d91260998dad9cc3f07de628a27c468c1f11c901` |
| 2 | `cfg-60a31486b06726a8` | `60 / 10 / 0.8 / 0.20 / 1.5 / 0.18` | 0.8528 | 0.1658 | 166.22 | 1.608 s | `15 / 109 / 42` | `60a31486b06726a85a3b109c016233042a8230a6925d3cbe645e7c2dbaa40b2f` |
| 3 | `cfg-00aa875ce65602ab` | `30 / 10 / 0.8 / 0.10 / 1.5 / 0.21` | 0.8537 | 0.1644 | 215.41 | 1.593 s | `18 / 144 / 39` | `00aa875ce65602ab60095bbc50114a8b12a4f1658c83b7a6a268d86fc1480a66` |
| 4 | `cfg-84416f5bf569371f` | `60 / 10 / 0.5 / 0.15 / 1.5 / 0.18` | 0.8602 | 0.1631 | 169.24 | 1.800 s | `15 / 112 / 42` | `84416f5bf569371f8740ac4e67059ef39348a9f809a02b36597f6f785a0b34aa` |
| 5 | `cfg-9a38ad3243a3e0c7` | `60 / 10 / 0.8 / 0.15 / 1.5 / 0.18` | 0.8528 | 0.1631 | 170.71 | 1.800 s | `15 / 112 / 42` | `9a38ad3243a3e0c7dbffd1bdca60924474dfb980195fc5b100598c53a2c88fc2` |

Selected candidate `configs/evaluation-v1.1.yaml` (`cfg-fdfceb765c2df9b0`, sweep index 193) updates `ear_threshold: 0.18`, `closed_seconds: 1.5`, `min_valid_seconds: 10.0`, and `min_coverage: 0.5` while keeping `window_seconds: 60.0`, `perclos_threshold: 0.20`, and all non-swept fields unchanged from `configs/evaluation-v1.yaml`.

## Deterministic validation pilot verification (T-148)

Replaying the 12 validation clips directly from `configs/evaluation-v1.1.yaml` via `replay_run_record` + `evaluate_method_runs` reproduced `cfg-fdfceb765c2df9b0` identically across all 3 methods (`outputs/results/nitymed-validation-v1.1/pilot-v1.1-comparison.json`, SHA-256 `0d8c88c4cef65b1f30effda6b9b74e4cf4168c6d4e35c761c83ab47d8e1cfe4f`):

| Method | TP | FP | FN | Precision | Recall | F1 | FA / valid hr | Primary system accuracy | Observed-only accuracy | Observation coverage | Mean detected latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 5 | 36 | 14 | 0.1220 | 0.2632 | 0.1667 | 160.33 | 0.4714 | 0.5460 | 0.8602 | 1.608 s |
| B: PERCLOS + yawn | 5 | 37 | 14 | 0.1190 | 0.2632 | 0.1639 | 164.79 | 0.4555 | 0.5276 | 0.8602 | 1.608 s |
| C: PERCLOS + head pose | 5 | 36 | 14 | 0.1220 | 0.2632 | 0.1667 | 160.33 | 0.4714 | 0.5460 | 0.8602 | 1.608 s |

Relative to the baseline, warm-up `UNKNOWN` time dropped from `335.24 s` (`8,381` intervals) to `118.88 s` (`2,972` intervals), raising valid duration from `591.96 s` to `808.32 s` (coverage `0.6299` -> `0.8602`), lifting primary system accuracy (`0.2860` -> `0.4714` for A/C), and cutting mean detected latency (`2.904 s` -> `1.608 s`). Note that relaxing warm-up exposes additional observed seconds (`216.36 s`) where `ear_threshold: 0.18` generates `8` additional false alarms (`28` -> `36` for A/C, `37` for B), slightly lowering event F1 (`0.1923` -> `0.1667`/`0.1639`) while improving FA/valid hr (`170.28` -> `160.33`/`164.79`).

## Limitations and next decision

- **Validation-only scope**: All numbers above reflect the 12 reviewed validation clips only. The 26 held-out test clips remain `pending` human review/annotation (T-159) and were not inspected, run, or scored.
- **Pending user freeze**: `configs/evaluation-v1.1.yaml` is a validation-selected candidate pending user review and freeze for T-158 before T-159/T-149 test execution.
- **Detector & data limitations**: False alarms remain high (`160.33--164.79` per valid hour), method C matches method A identically at `head_pose_reference_degrees: 0.0`, annotations come from one reviewer with disclosed duration normalization, and participant IDs and condition tags remain unavailable. Latency covers only the 5 detected events (14 missed).
