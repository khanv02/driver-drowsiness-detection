# NITYMED validation evaluation v1.1

Date: 2026-10-26 (updated 2026-12-18 with T-158 freeze and Protocol v1.2 held-out link)
Status: validation-selected config (`configs/evaluation-v1.1.yaml`, `cfg-2968adb87a17c8fd`) **frozen on 2026-12-18 (`T-158`)** and evaluated once on held-out test clips in [heldout-evaluation-v1.2.md](heldout-evaluation-v1.2.md); values below are validation-only measurements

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
| `configs/evaluation-v1.1.yaml` (frozen file, `T-158`) | `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba` *(pre-freeze candidate `b760e599...`)* |
| Canonical config (`cfg-2968adb87a17c8fd`, Stage 2 selected) | `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f` |
| Stage 1 base config (`cfg-627e2569290fb5a8`, canonical) | `627e2569290fb5a8a2bcc7593131e2b8340e86f28d04b9ccf442d7d1271ee4fc` |
| Validation worklist | `f0de455c376b09bec6dd5585208ec8cafbbf002f93ce390248cb8738a149891b` |
| Validation annotations | `c27d4c01b0b37fba8b58bae7893241c94222e7c4c908c06ef241beebb5d74f21` |
| Batch plan (`batch-plan.json`) | `0404c1dae4dff6773480d24b0b1b27990ec01bfc5efd24f59b25543bd8f07da0` |
| Plan identity (`plan_sha256`) | `9b95149bb468afd478c29859744649992dcaec5e6f695684a554a3660bb6c82f` |
| Baseline comparison (`comparison.json`) | `d0d02d8596e03e5d77555a34be2501511d02d10fda672de391eac6f9cd8778e7` |
| Stage 1 replay sweep (`sweep-v1.1-stage1.json`, file) | `6af0e60c9d484464057fc75781698cba2f5a6ffa02124a856bc3e49238556a19` |
| Stage 1 replay sweep (`sweep_sha256`, canonical) | `887d6c17ab547aee50e84f7afb1b90effdd8bef45728dce2b8789d914f5b52ec` |
| Stage 2 replay sweep (`sweep-v1.1-stage2.json`, file) | `cf8dde6cc260c74ec23b07d2ccbb279d076995782fa9d6e7a1c6aaf68a732efe` |
| Stage 2 replay sweep (`sweep_sha256`, canonical) | `045ce808052f65f3723b15087646936fb811ae513d26176340508d55cbc3d4c4` |
| Pilot verification (`pilot-v1.1-comparison.json`, file) | `38008a7c9bf31d577926d4ba34e6f3e074eb8c44340517cff90ad66b6d945af6` |

*(Superseded artifacts: the earlier single-stage `sweep-v1.1.json` (`fc518e1041af61abfa091df1aa5557f7cb97a3cd11847b425f777864c0bc3f6b`, candidate `cfg-fdfceb765c2df9b0`) and earlier pilot (`0d8c88c4cef65b1f30effda6b9b74e4cf4168c6d4e35c761c83ab47d8e1cfe4f`) are replaced by the 2-stage sweep and updated pilot below.)*

The ignored machine-readable outputs live under `outputs/results/nitymed-validation-v1.1/`. The baseline batch used commit `c6d89884bfc3828d15a9951112d8735867a3339a`, seed 42, Protocol `drowsyalert-video-eval-v1.1` (`early_tolerance=1.0 s`, `late_tolerance=2.0 s`, `bin_seconds=1.0 s`, `positive_fraction=0.5`, `reference_label=microsleep`), and `configs/evaluation-v1.yaml`.

## Baseline results (`configs/evaluation-v1.yaml`)

There were 19 reviewed primary microsleep events across 939.72 eligible seconds.

| Method | TP | FP | FN | Precision | Recall | F1 | Primary system accuracy | Observation coverage | Mean detected latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2860 | 0.6299 | 2.904 s |
| B: PERCLOS + yawn | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2701 | 0.6299 | 2.904 s |
| C: PERCLOS + head pose | 5 | 28 | 14 | 0.1515 | 0.2632 | 0.1923 | 0.2860 | 0.6299 | 2.904 s |

Each method processed 23,493 frames. Five of 19 reference events were matched; 14 were missed. The false-alarm rate was 170.28 per valid observed hour, and 335.24 of 347.76 unknown seconds came from the 30-second minimum-valid warm-up.

## Offline 2-stage validation replay sweep (T-158)

To reduce false alarms from the prior ~160 FA/valid hr candidate and differentiate Method B (`yawn`) and Method C (`head pose`) from Method A (`PERCLOS`) using only stored validation observations, offline replay expanded into two sequential stages:

1. **Stage 1 (`sweep-v1.1-stage1.json`, 150 candidates):** Starting from the prior warm-up-relaxed base (`min_valid_seconds: 10.0`, `min_coverage: 0.5`, `cfg-fdfceb765c2df9b0`), swept core PERCLOS and EAR thresholds across `window_seconds` in `{30.0, 60.0}`, `ear_threshold` in `{0.10, 0.12, 0.14, 0.16, 0.18}`, `perclos_threshold` in `{0.20, 0.25, 0.30, 0.35, 0.40}`, and `closed_seconds` in `{1.5, 2.0, 2.5}` (`2 * 5 * 5 * 3 = 150` combinations). All `150` candidates passed `aggregate.min_coverage >= 0.85` (max `0.8602`).
2. **Stage 2 (`sweep-v1.1-stage2.json`, 144 candidates):** Fixing the Stage 1 base (`cfg-627e2569290fb5a8`, keeping `head_pose_reference_degrees: 0.0`), swept Method B and Method C cue thresholds across `combined_perclos_threshold` in `{0.10, 0.15}`, `yawn_threshold` in `{0.35, 0.45, 0.55}`, `yawn_seconds` in `{1.0, 1.5}`, `yawn_count` in `{1, 2}`, `head_down_degrees` in `{10.0, 12.0, 15.0}`, and `head_down_seconds` in `{1.0, 1.5}` (`2 * 3 * 2 * 2 * 3 * 2 = 144` combinations). All `144` candidates passed `aggregate.min_coverage >= 0.85` (all at `0.8591`).

Two ranking rules were applied at each stage:
- **Overall (`Table 1A` / `Table 2A`):** Require `aggregate.min_coverage >= 0.85`, maximize `aggregate.mean_f1`, then tie-break by lowest `aggregate.max_false_alarms_per_valid_hour` and lowest `aggregate.mean_detected_latency_seconds`.
- **Low-FA (`Table 1B` / `Table 2B`):** Require `aggregate.min_coverage >= 0.85`, `aggregate.max_false_alarms_per_valid_hour <= 60.0`, and `aggregate.total_tp > 0`; rank by highest `aggregate.mean_f1`, then highest mean A/B/C `primary_system_accuracy`, then lowest `aggregate.max_false_alarms_per_valid_hour`.

### Stage 1: Table 1A — Top-5 overall (`min_coverage >= 0.85`)

| Rank | Candidate ID | Params (`win / ear / perclos / closed`) | Min cov | Mean F1 | Max FA / valid hr | Mean latency | Total TP / FP / FN (A+B+C) | Mean sys acc | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---:|---|
| 1 | `cfg-3309792422d0b835` | `60 / 0.18 / 0.40 / 1.5` | 0.8602 | 0.5640 | 80.17 | 1.149 s | `42 / 50 / 15` | 0.7772 | `3309792422d0b835532043d99f1a1c597070d8823d4a6d0ba8dc68305da8e82a` |
| 2 | `cfg-627e2569290fb5a8` | `60 / 0.18 / 0.40 / 2.0` | 0.8591 | 0.5413 | 53.51 | 1.444 s | `33 / 32 / 24` | 0.7740 | `627e2569290fb5a8a2bcc7593131e2b8340e86f28d04b9ccf442d7d1271ee4fc` |
| 3 | `cfg-fd7232ee45ee934a` | `60 / 0.18 / 0.40 / 2.5` | 0.8586 | 0.5313 | 44.62 | 1.664 s | `30 / 26 / 27` | 0.7730 | `fd7232ee45ee934a59e2ce97724786999398adecc8138e828e7d7db9b67e52b2` |
| 4 | `cfg-7a1336871161a4e1` | `60 / 0.16 / 0.40 / 1.5` | 0.8595 | 0.5040 | 66.85 | 1.185 s | `33 / 41 / 24` | 0.7846 | `7a1336871161a4e117927578eedb394c5fea3486ed0d56b1f54eb82c241cb213` |
| 5 | `cfg-453d2e6d0c0f946d` | `60 / 0.16 / 0.40 / 2.0` | 0.8590 | 0.4782 | 49.06 | 1.538 s | `27 / 29 / 30` | 0.7825 | `453d2e6d0c0f946d057f6602b5a9655a34bd8eb7fd36f0b7ae3ddb3a0429033a` |

### Stage 1: Table 1B — Top-5 low-FA (`<= 60 FA/hr`, `TP > 0`; `69/150` qualify)

| Rank | Candidate ID | Params (`win / ear / perclos / closed`) | Min cov | Mean F1 | Max FA / valid hr | Mean latency | Total TP / FP / FN (A+B+C) | Mean sys acc | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---:|---|
| 1 | `cfg-627e2569290fb5a8` | `60 / 0.18 / 0.40 / 2.0` | 0.8591 | 0.5413 | 53.51 | 1.444 s | `33 / 32 / 24` | 0.7740 | `627e2569290fb5a8a2bcc7593131e2b8340e86f28d04b9ccf442d7d1271ee4fc` |
| 2 | `cfg-fd7232ee45ee934a` | `60 / 0.18 / 0.40 / 2.5` | 0.8586 | 0.5313 | 44.62 | 1.664 s | `30 / 26 / 27` | 0.7730 | `fd7232ee45ee934a59e2ce97724786999398adecc8138e828e7d7db9b67e52b2` |
| 3 | `cfg-453d2e6d0c0f946d` | `60 / 0.16 / 0.40 / 2.0` | 0.8590 | 0.4782 | 49.06 | 1.538 s | `27 / 29 / 30` | 0.7825 | `453d2e6d0c0f946d057f6602b5a9655a34bd8eb7fd36f0b7ae3ddb3a0429033a` |
| 4 | `cfg-b0fda1fe5f1d5df4` | `30 / 0.14 / 0.40 / 1.5` | 0.8595 | 0.4658 | 53.48 | 1.142 s | `27 / 32 / 30` | 0.7956 | `b0fda1fe5f1d5df4ec4f16962c602dbd61294899dfb22414986afae889cc1c05` |
| 5 | `cfg-5106b27bb94b18cb` | `60 / 0.16 / 0.40 / 2.5` | 0.8585 | 0.4619 | 40.16 | 1.825 s | `24 / 23 / 33` | 0.7814 | `5106b27bb94b18cbb37909e763b3ab442737b7dd72ffab76f4b8e6d1ca58f776` |

Table 1B #1 (`cfg-627e2569290fb5a8`, sweep index 149) was selected as the Stage 1 base: compared with Table 1A #1 (`cfg-3309792422d0b835`), it cuts `max_false_alarms_per_valid_hour` from `80.17` to `53.51` at a cost of `-0.0227` mean F1 (`0.5640` -> `0.5413`). Note that `perclos_threshold: 0.40` sits at the upper edge of the Stage 1 grid.

### Stage 2: Table 2A — Top-5 overall (`min_coverage >= 0.85`)

All 10 rows in Tables 2A and 2B share identical event-level aggregates: `min_coverage = 0.8591`, `mean_f1 = 0.5482`, `max_false_alarms_per_valid_hour = 53.51`, `mean_detected_latency_seconds = 1.570 s`, and `Total TP / FP / FN (A+B+C) = 34 / 33 / 23`.

| Rank | Candidate ID | Params (`comb / yThr / yS / yCnt / hdDeg / hdS`) | Min cov | Mean F1 | Max FA / valid hr | Mean latency | Total TP / FP / FN | Mean sys acc | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---:|---|
| 1 | `cfg-b12f4b3ce6ffea9f` | `0.15 / 0.35 / 1.0 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7790 | `b12f4b3ce6ffea9f4c017f43dd81fa62a3dc22c3564372818970e1e8e3bb195a` |
| 2 | `cfg-dc428948b883c07f` | `0.15 / 0.35 / 1.5 / 1 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7758 | `dc428948b883c07f67a6c4f9a0fc53c8330f07b9871d24950fc6afc140d9820d` |
| 3 | `cfg-2968adb87a17c8fd` | `0.15 / 0.35 / 1.5 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7793 | `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f` |
| 4 | `cfg-8674f44b2a4f8e7e` | `0.15 / 0.45 / 1.0 / 1 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7758 | `8674f44b2a4f8e7ea3d698078aa095de9b1244b1c17e1043ac33a1ceb186bf48` |
| 5 | `cfg-894a25b5db9a0b77` | `0.15 / 0.45 / 1.0 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7790 | `894a25b5db9a0b77670533832a7aca20088dc553a6d6a849edd2bcdd7180e59c` |

### Stage 2: Table 2B — Top-5 low-FA (`<= 60 FA/hr`, `TP > 0`; `66/144` qualify)

| Rank | Candidate ID | Params (`comb / yThr / yS / yCnt / hdDeg / hdS`) | Min cov | Mean F1 | Max FA / valid hr | Mean latency | Total TP / FP / FN | Mean sys acc | Config SHA-256 |
|---:|---|---|---:|---:|---:|---:|---|---:|---|
| 1 | `cfg-2968adb87a17c8fd` | `0.15 / 0.35 / 1.5 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7793 | `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f` |
| 2 | `cfg-671fd33af8029f19` | `0.15 / 0.45 / 1.5 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7793 | `671fd33af8029f19af81c8a446c4ff154bfcf50e93fe6f0814efc426eb2e0011` |
| 3 | `cfg-30fc298efa760f45` | `0.15 / 0.55 / 1.5 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7793 | `30fc298efa760f45b0082c1a3f51278366bd5afdb2c334a2e0a47638e2f3170b` |
| 4 | `cfg-b12f4b3ce6ffea9f` | `0.15 / 0.35 / 1.0 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7790 | `b12f4b3ce6ffea9f4c017f43dd81fa62a3dc22c3564372818970e1e8e3bb195a` |
| 5 | `cfg-894a25b5db9a0b77` | `0.15 / 0.45 / 1.0 / 2 / 12.0 / 1.0` | 0.8591 | 0.5482 | 53.51 | 1.570 s | `34 / 33 / 23` | 0.7790 | `894a25b5db9a0b77670533832a7aca20088dc553a6d6a849edd2bcdd7180e59c` |

**Stage 2 divergence & selection:** Method A remains fixed across all 144 Stage 2 candidates at `TP=11, FP=10, FN=8` (`F1=0.5500`). Methods B and C now diverge slightly from A: Method B yields 4 distinct outcomes across the grid without beating A (best `TP=11, FP=11, FN=8`, `F1=0.5366`), while Method C yields 9 distinct outcomes and gains `+1 TP` (best `TP=12, FP=12, FN=7`, `F1=0.5581`). Candidate `cfg-2968adb87a17c8fd` (Table 2B #1, sweep index 93; tied at the top of Table 2A on F1/FA/latency with the highest mean primary system accuracy `0.7793`) was written to `configs/evaluation-v1.1.yaml` (pre-freeze candidate SHA-256 `b760e599c9ca414a0d38316164f6b4a3892a1e81fbca8b9a3d753da862c1fb04`) and subsequently frozen by the project owner on 2026-12-18 (frozen file SHA-256 `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba`, unchanged canonical SHA-256 `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f`).

Updated `configs/evaluation-v1.1.yaml` parameters (`head_pose_reference_degrees: 0.0` and all non-swept fields unchanged from `configs/evaluation-v1.yaml`):
- Core PERCLOS / EAR: `window_seconds: 60.0`, `min_valid_seconds: 10.0`, `min_coverage: 0.5`, `ear_threshold: 0.18`, `closed_seconds: 2.0`, `perclos_threshold: 0.40`
- Auxiliary cues (Methods B & C): `combined_perclos_threshold: 0.15`, `yawn_threshold: 0.35`, `yawn_seconds: 1.5`, `yawn_count: 2`, `head_pose_reference_degrees: 0.0`, `head_down_degrees: 12.0`, `head_down_seconds: 1.0`

## Deterministic validation pilot verification (T-148)

Replaying the 12 validation clips directly from `configs/evaluation-v1.1.yaml` via `replay_run_record` + `evaluate_method_runs` reproduced `cfg-2968adb87a17c8fd` identically across all 3 methods (`outputs/results/nitymed-validation-v1.1/pilot-v1.1-comparison.json`, SHA-256 `38008a7c9bf31d577926d4ba34e6f3e074eb8c44340517cff90ad66b6d945af6`, 19 reference events, `23,493` frames per method, `807.32 s` valid, `132.40 s` unknown):

| Method | TP | FP | FN | Precision | Recall | F1 | FA / valid hr | Primary system accuracy | Observed-only accuracy | Observation coverage | Mean detected latency |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 11 | 10 | 8 | 0.5238 | 0.5789 | 0.5500 | 44.59 | 0.7828 | 0.9067 | 0.8591 | 1.444 s |
| B: PERCLOS + yawn | 11 | 11 | 8 | 0.5000 | 0.5789 | 0.5366 | 49.05 | 0.7722 | 0.8945 | 0.8591 | 1.444 s |
| C: PERCLOS + head pose | 12 | 12 | 7 | 0.5000 | 0.6316 | 0.5581 | 53.51 | 0.7828 | 0.9067 | 0.8591 | 1.823 s |

Relative to the baseline (`configs/evaluation-v1.yaml`), warm-up `UNKNOWN` time dropped from `335.24 s` (`8,381` intervals) to `119.88 s` (`2,997` intervals), raising valid duration from `591.96 s` to `807.32 s` (coverage `0.6299` -> `0.8591`), lifting primary system accuracy (`0.2860` -> `0.7828` for A/C; `0.2701` -> `0.7722` for B), cutting false alarms per valid hour (`170.28` -> `44.59`–`53.51`), raising event F1 (`0.1923` -> `0.5366`–`0.5581`), and reducing mean detected latency (`2.904 s` -> `1.444 s` for A/B, `1.823 s` for C across 12 detected events).

## Limitations and next decision

- **Validation-only scope**: All numbers above reflect the 12 human-reviewed validation clips only and are **not** held-out test results. The 26 held-out test clips remained untouched during all validation tuning; their subsequent one-way AI-blind evaluation (`T-149`) is reported separately in [heldout-evaluation-v1.2.md](heldout-evaluation-v1.2.md).
- **Freeze completed**: `configs/evaluation-v1.1.yaml` (`cfg-2968adb87a17c8fd`) was frozen by the project owner on 2026-12-18 (`T-158`) with parameters byte-for-byte unchanged before held-out execution.
- **Optimistic tuning & small A/B/C deltas**: All 2-stage sweep candidates were evaluated and selected on the same 12 validation clips (and `perclos_threshold: 0.40` hits the upper boundary of the Stage 1 grid), so these validation figures are optimistic. The A/B/C differences are only `1`–`2` events (`11`–`12` TP, `10`–`12` FP) and are not statistically significant.
- **Detector & data limitations**: Latency covers only detected events (`11` for A/B and `12` for C; `7`–`8` missed), annotations come from one reviewer with disclosed duration normalization, participant IDs and condition tags remain `unknown`/unavailable, and CEW metrics describe eye-image classification only.
