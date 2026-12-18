# NITYMED held-out evaluation v1.2

Date: 2026-12-18
Protocol: `drowsyalert-video-eval-v1.2`
Status: **Official one-way held-out A/B/C test evaluation complete (`T-149` / `T-027`)** under frozen `configs/evaluation-v1.1.yaml` (`T-158`) and AI-blind visual test annotations (`T-159`, `T-139`)

## Scope, freeze, and artifact provenance

On 2026-12-18, the project owner froze `configs/evaluation-v1.1.yaml` (header-only update preserving all parameters of `cfg-2968adb87a17c8fd`) and authorized Protocol Amendment v1.2 (`ai_visual_blind_review`) to annotate and score the 26 held-out NITYMED `test` clips exactly once (`seed=42`, `code_revision=bef20eb38c8940ac2b26886f1eb56c18d3f7562c`, `early_tolerance=1.0 s`, `late_tolerance=2.0 s`, `bin_seconds=1.0 s`, `positive_fraction=0.5`, `reference_label=microsleep`).

- **Partition isolation**: `evaluation-split-v1.1.csv` (`2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047`) separates the `12` `validation` clips (`6` microsleep + `6` yawning) from the `26` `test` clips (`13` microsleep + `13` yawning) with `0` clip or hash overlap.
- **Test annotations (`v1.2`)**: `test-annotations-v1.2-ai-blind.csv` contains `159` intervals across `25` of `26` test clips (`P1043114_720` was reviewed with `0` events): `108` `microsleep` and `51` `yawn`. All rows carry `split=test`, `annotation_source="ai_visual_blind_review"`, `annotator_id="ai-visual-blind-reviewer"`, `adjudication="not_applicable"`, and `confidence="not_provided"`, with `0` validation clips, and pass `validate_annotations(..., require_final=True)`. The 12 validation clips retain `independent_human_review` (`single_reviewer`) in `validation-annotations-v1.1.csv`.
- **Execution**: `78 / 78` batch runs (`26` clips x `3` methods, `50,291` frames per method) completed with `0` failures or skips under `landmark_ear` eye evidence and `head_pose_reference_degrees: 0.0`.

| Artifact | SHA-256 / Identity |
|---|---|
| `configs/evaluation-v1.1.yaml` (frozen file) | `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba` |
| Canonical config (`cfg-2968adb87a17c8fd`) | `2968adb87a17c8fd0d911f472ad16f3e70342315f198c7352c058feef961df1f` |
| Canonical split (`evaluation-split-v1.1.csv`) | `2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047` |
| `data/processed/nitymed/test-worklist-v1.2-ai-blind.csv` | `48d3a2dd219d60fb0a51bb2d935d72db49cfdd486edeabd8abc7b3b1afdbb0cd` |
| `data/processed/nitymed/test-annotations-draft-v1.2-ai-blind.csv` | `d9ff76915563801b2f252fe405eee507a9eb268f169289b351dfe467002ba6ed` |
| `data/processed/nitymed/test-annotations-v1.2-ai-blind.csv` (file) | `fa6860b70d639f00aae34baeae64a54a44e29d8c92b428dea7d62e7efd43b77f` |
| `annotation_manifest_sha256` (canonical) | `ccfced3fd6682af0f70861bc1870603a9ca497a148cfc9ff5a3a4694122b08f7` |
| `outputs/results/nitymed-test-v1.2/batch-plan.json` (file) | `7bc5f5e5fc4343d92b10adadc2bd66d842a8aa48b6cf6ba8d493a8f5b4f5d283` |
| Batch plan identity (`plan_sha256`) | `3922107c0e375a916304371bc8a61fc0849350b8c24f4fc367fda30a00433d91` |
| `outputs/results/nitymed-test-v1.2/comparison.json` (file) | `93d47c451d2d300c5471a128c3ca6d83b0cdbf614e79b882e3790a6a7038f5a5` |

## Official held-out A/B/C results (`108` reference `microsleep` events)

Total eligible media duration is `2,011.64 s` (`0.5588 h`), valid observed duration is `1,714.84 s` (`0.4763 h`), and `UNKNOWN` duration is `296.80 s` (`0.8525` interval observation coverage). In the 1-second system-Accuracy grid (`2,021` total bins), `1,740` bins are observed and `281` bins are `UNKNOWN` (`0.8610` bin observation coverage).

| Method | Alerts | TP | FP | FN | Precision | Recall | F1 | FA / valid hr | Mean latency | Median latency | Primary sys acc | Observed-only acc | Coverage | Mean proc (ms/frame) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A: PERCLOS | 11 | 7 | 4 | 101 | 0.6364 | 0.0648 | 0.1176 | 8.40 | 1.624 s | 1.800 s | 0.7476 | 0.8684 | 0.8525 | 25.20 ms |
| B: PERCLOS + yawn | 14 | 7 | 7 | 101 | 0.5000 | 0.0648 | 0.1148 | 14.70 | 1.624 s | 1.800 s | 0.7209 | 0.8374 | 0.8525 | 11.93 ms |
| C: PERCLOS + head pose | 22 | 14 | 8 | 94 | 0.6364 | 0.1296 | 0.2154 | 16.79 | 1.524 s | 1.480 s | 0.7472 | 0.8678 | 0.8525 | 11.86 ms |

System-bin counts (`2,021` total bins, `281` `UNKNOWN` bins, `219` `FN` bins, `4` `TP` bins across all methods):
- **Method A**: `1,511 / 2,021` correct (`tp=4, fp=10, tn=1507, fn=219`), primary accuracy `0.7476`, observed-only accuracy `0.8684`.
- **Method B**: `1,457 / 2,021` correct (`tp=4, fp=64, tn=1453, fn=219`), primary accuracy `0.7209`, observed-only accuracy `0.8374`.
- **Method C**: `1,510 / 2,021` correct (`tp=4, fp=11, tn=1506, fn=219`), primary accuracy `0.7472`, observed-only accuracy `0.8678`.

## Observation-loss, latency, and throughput breakdown

- **Shared `UNKNOWN` breakdown (`296.80 s` across `7,420` intervals, identical across A/B/C):**
  - `Window warming up: insufficient valid coverage`: `260.64 s` (`6,516` intervals)
  - `No face`: `33.24 s` (`831` intervals)
  - `Multiple faces`: `2.76 s` (`69` intervals)
  - `right eye too small`: `0.16 s` (`4` intervals)
- **Latency distribution (matched events only):**
  - **Methods A & B (`7` detected, `101` missed):** mean `1.624 s`, median `1.800 s`, min `0.160 s`, max `3.960 s`.
  - **Method C (`14` detected, `94` missed):** mean `1.524 s`, median `1.480 s`, min `0.160 s`, max `3.960 s`.
- **Runtime processing throughput (declared host CPU, separate from media-time alert latency):**
  - **Method A:** mean `25.20 ms/frame` (median `28.87 ms`, wall `1,453.03 s`).
  - **Method B:** mean `11.93 ms/frame` (median `11.55 ms`, wall `734.85 s`).
  - **Method C:** mean `11.86 ms/frame` (median `11.53 ms`, wall `725.41 s`).

## Exported report tables (`T-170`, `outputs/results/report-tables-v1.2/`)

`scripts/export_report_tables.py` exported the CEW held-out eye-classification summary, the held-out NITYMED A/B/C comparison, and the validation Stage 2 Top-5 sweep table:

| Exported file | SHA-256 |
|---|---|
| `outputs/results/report-tables-v1.2/cew_classification_summary.md` | `0d7feed675f25cde316044297926c0de2d717290d5830bf7c662f56ca519ae4c` |
| `outputs/results/report-tables-v1.2/cew_classification_summary.csv` | `347f85b43b8d2e3f26bcfc00c5826eb539a6b833871cc5c35cb1f56262723425` |
| `outputs/results/report-tables-v1.2/abc_comparison.md` | `70e1efb984f53a3d6a5af88edbe4e35b1d266172924ae996851c2a0752456991` |
| `outputs/results/report-tables-v1.2/abc_comparison.csv` | `5287f2f50c7c4c78f8f81baa68da70d49b2c424f8638266cc2948a966bdf9dac` |
| `outputs/results/report-tables-v1.2/sweep_top_k.md` | `7fb493bd53b335b44a17ac3698b8394cc42f5c631367e49c5247b98c6826d843` |
| `outputs/results/report-tables-v1.2/sweep_top_k.csv` | `4c8ca14888fa3b52389366ffc6b44c36e7ba4d328ac1a288e00ef8ccb2b02b9c` |

## Limitations and honest interpretation

- **AI-blind annotation (`v1.2`)**: Held-out test timestamps come from `ai_visual_blind_review` (`adjudication=not_applicable`) over 1-fps overview and 0.25-s zoom contact sheets, strictly blind to DrowsyAlert/EAR/MAR/pose/PERCLOS outputs. This is **not** independent human review or clinical/driving adjudication.
- **Clip-disjoint split only**: NITYMED lacks participant IDs, so validation and test clips may share subjects; results do not claim subject-independent generalization.
- **Below `>= 0.90` system Accuracy goal & low event recall**: Primary 1-second system Accuracy (`0.7209`–`0.7476`) and event recall (`0.0648` for A/B, `0.1296` for C) are substantially below the `>= 0.90` research target and much lower than the validation sweep recall (`0.5789`–`0.6316`). Only static CEW eye-image classification (`0.9080` Accuracy) met `>= 0.90`.
- **A/B/C cue comparison**: On held-out clips, Method C (`PERCLOS + head pose`) doubled matched events relative to A (`14` vs `7`, F1 `0.2154` vs `0.1176`) at the cost of `4` more false alarms (`8` vs `4`, `16.79` vs `8.40` FA/valid hr), whereas Method B (`PERCLOS + yawn`) added `3` false alarms (`7` vs `4`, F1 `0.1148`) with no TP gain (`7`).
- **Missing condition labels & prototype scope**: All `159` annotations carry `unknown` for `glasses`, `lighting`, and `head_movement`. Latency summarizes only matched detections (`94`–`101` events missed). DrowsyAlert remains an advisory research prototype, not a certified safety or medical device.
