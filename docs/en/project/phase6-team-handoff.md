# Phase 6 team handoff

This page is the short onboarding guide for a teammate helping with the remaining
experimental evaluation work. It does not replace the frozen protocol in
[`evaluation-protocol.md`](../research/evaluation-protocol.md).

## Current status

Phase 6 is not complete. The protocol, NITYMED audit, deterministic 38-clip split,
annotation tooling, metrics, batch runner, deterministic report exporter (`T-170`), all
12 validation annotations, the first 36-run A/B/C validation baseline, the validation
replay sweep (`T-157`), candidate config [`configs/evaluation-v1.1.yaml`](../../../configs/evaluation-v1.1.yaml),
and deterministic validation pilot verification (`T-148`) are complete.

The remaining dependency order is:

1. `T-158`: owner review and freeze of one validation configuration (`configs/evaluation-v1.1.yaml`);
2. `T-159`: independent blind review of the 26 held-out test clips without viewing model output;
3. `T-139` / `T-024`: validate and export the final annotation manifest, split, condition tags, and hashes;
4. `T-149` / `T-027`: run held-out A/B/C once and publish the audited comparison;
5. `T-170`: export deterministic held-out Markdown and CSV report tables from the saved comparison JSON.

Only the selected 26 test clips require further review, not all 126 NITYMED videos.
Every selected clip must be reviewed even when it contains no qualifying event. Keeping
fewer clips would require an explicit protocol amendment and would weaken the study.

## Held-out test MP4 integrity audit (read-only)

A read-only Python integrity audit of `data/processed/nitymed/evaluation-worklist-v1.1.csv`
and `data/raw/nitymed/DSM_Dataset-HDTV720/` confirmed all 26 held-out test clips are
present and valid for blind human review (`T-159`), with zero held-out inference or
scoring executed:

- Canonical split identity (`evaluation-split-v1.1.csv`): `2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047` (`12` `validation` clips `reviewed`, `26` `test` clips `pending`, `0` clip overlap).
- Local manifest / worklist hashes: `video-manifest.csv` (`a041337820fdf8956888667ecbc194fe3907081148062bd8ae9763c6b7883747`), `evaluation-split-v1.1.csv` (`13f0133e0b729a1b45fb480dab32cccea64aabe37154f130005e5ed15ddcf65e`), and `evaluation-worklist-v1.1.csv` (`3dbf0b80eadb6bdfc3c3eb51ede0ac7b63a72942948b53699bb8618975e04378`).
- Raw test MP4s verified present: `26/26` (`13` microsleep, `13` yawning).
- SHA-256 matched against `data/processed/nitymed/video-manifest.csv`: `26/26` (`0` mismatches).
- `cv2.VideoCapture` frame-0 decode verified: `26/26` (`0` decode failures).
- Media properties across all `26` test clips: `1280x720` resolution, `25.0` FPS (`25.0`–`25.0`), total duration `2,011.64 s`.
- Review state: all `26` test clips remain `review_status=pending` awaiting blind human review (`T-159`).

## Data handoff

The dataset, worklists, schedules, and annotation drafts are intentionally excluded from
Git. Before beginning T-159, obtain these items from the maintainer through an approved
private channel:

- `data/raw/nitymed/DSM_Dataset-HDTV720/`;
- `data/processed/nitymed/video-manifest.csv`;
- `data/processed/nitymed/evaluation-worklist-v1.1.csv`;
- `data/processed/nitymed/review-schedule-v1.1.csv`;
- the current `evaluation-annotations-draft-v1.1.csv` and its backups.

Do not upload any of those artifacts to GitHub. Confirm that the split identity is
`2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047`
and work from a clean branch off `main`. If the identities or membership do
not match [`evaluation-split-v1.1.md`](../research/evaluation-split-v1.1.md), stop and contact the
maintainer instead of generating a replacement split.

## Independent review procedure

Reviewers must remain blind to DrowsyAlert predictions, EAR, PERCLOS, MAR, head-pose
output, and previous model alerts. Run one clip with:

```powershell
uv run python scripts/annotate_video_events.py review `
  --root data/raw/nitymed/DSM_Dataset-HDTV720 `
  --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
  --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
  --clip-id P1042756_720
```

Controls:

- `Space`: play or pause;
- `A` / `D`: seek backward or forward one second;
- `2`: start/end a microsleep interval;
- `3`: start/end a yawn interval;
- `U`: remove the latest interval for the current clip;
- `Q`: save and exit.

For microsleep clips, record a complete visible sleep/awareness-loss episode and ignore
ordinary blinks or momentary eye closures. For yawning clips, record the complete clear
yawn and ignore ordinary mouth movement. When an onset or offset is uncertain, pause and
seek; do not infer it from the category folder. A clip may legitimately have zero events.

After each clip, tell the maintainer the clip ID is complete. The maintainer checks
bounds, labels, accidental short presses, and overlap before changing
`review_status=reviewed`. Do not manually normalize or delete another reviewer's events.

## Test review batches (`T-159`)

Work through one batch at a time. The order alternates categories and makes recovery
from an interrupted session straightforward.

| Batch | Clip IDs |
|---|---|
| 1 | `P1042756_720`, `P1042748_720`, `P1042757_720`, `P1042764_720` |
| 2 | `P1042767_720`, `P1042769_720`, `P1042772_720`, `P1042795_720` |
| 3 | `P1042786_720`, `P1042796_720`, `P1042787_720`, `P1042799_720` |
| 4 | `P1042793_720`, `P1043083_720`, `P1043067_720`, `P1043085_720` |
| 5 | `P1043068_720`, `P1043094_720`, `P1043075_720`, `P1043100_720` |
| 6 | `P1043114_720`, `P1043101_720`, `P1043122_720`, `P1043119_720` |
| 7 | `P1043129_720`, `P1043134_720` |

Copy-paste PowerShell commands for each of the 7 review batches (`Q` saves and quits each clip before the next opens):

```powershell
# Batch 1
@("P1042756_720", "P1042748_720", "P1042757_720", "P1042764_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 2
@("P1042767_720", "P1042769_720", "P1042772_720", "P1042795_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 3
@("P1042786_720", "P1042796_720", "P1042787_720", "P1042799_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 4
@("P1042793_720", "P1043083_720", "P1043067_720", "P1043085_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 5
@("P1043068_720", "P1043094_720", "P1043075_720", "P1043100_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 6
@("P1043114_720", "P1043101_720", "P1043122_720", "P1043119_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}

# Batch 7
@("P1043129_720", "P1043134_720") | ForEach-Object {
  uv run python scripts/annotate_video_events.py review `
    --root data/raw/nitymed/DSM_Dataset-HDTV720 `
    --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
    --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
    --clip-id $_
}
```

## Stage 2 commands (run ONLY after `T-158` freeze and `T-159` blind review)

Do **not** execute any Stage 2 command until the project owner has frozen
[`configs/evaluation-v1.1.yaml`](../../../configs/evaluation-v1.1.yaml) (`T-158`), all 26
`test` rows in `data/processed/nitymed/evaluation-worklist-v1.1.csv` have passed
maintainer verification with `review_status=reviewed` (`T-159`), and the maintainer is
ready for the single held-out evaluation pass. See also
[`annotation-review.md`](../guides/annotation-review.md) and
[`evaluation-execution.md`](../guides/evaluation-execution.md).

1. **Step 1 (`T-139`) — Validate and export the final annotation manifest** (ensure `--output` does not already exist; pass `--annotation-source`, `--annotator-id`, `--adjudication`, and `--confidence` matching the review):

```powershell
uv run python scripts/annotate_video_events.py export `
  --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
  --draft data/processed/nitymed/evaluation-annotations-draft-v1.1.csv `
  --output data/processed/nitymed/evaluation-annotations-v1.1.csv `
  --annotation-source independent_human_review `
  --annotator-id reviewer-1 `
  --adjudication single_reviewer `
  --confidence not_provided
```

2. **Step 2 (`T-149` / `T-027`) — Run held-out A/B/C evaluation once on `--partition test`** (on a clean commit with the frozen `configs/evaluation-v1.1.yaml` and Protocol `drowsyalert-video-eval-v1.1` matching parameters):

```powershell
$codeRevision = git rev-parse HEAD
uv run python scripts/run_video_evaluation.py `
  --manifest data/processed/nitymed/video-manifest.csv `
  --worklist data/processed/nitymed/evaluation-worklist-v1.1.csv `
  --video-root data/raw/nitymed/DSM_Dataset-HDTV720 `
  --output outputs/results/nitymed-test-v1.1 `
  --partition test `
  --split-id 2e4e0ea7eb2e529ea2db2f692444768a4de91023d9ce29829bcbdab911cbd047 `
  --code-revision $codeRevision `
  --seed 42 `
  --config configs/evaluation-v1.1.yaml `
  --annotations data/processed/nitymed/evaluation-annotations-v1.1.csv `
  --early-tolerance 1.0 `
  --late-tolerance 2.0 `
  --bin-seconds 1.0 `
  --positive-fraction 0.5 `
  --reference-label microsleep
```

3. **Step 3 (`T-170`) — Export deterministic held-out Markdown and CSV report tables** (pass `--overwrite` if refreshing an existing output directory, and optionally `--sweep` to include validation sweep tables):

```powershell
uv run python scripts/export_report_tables.py `
  --cew-metrics outputs/results/eye_cnn-heldout/metrics.json `
  --comparison outputs/results/nitymed-test-v1.1/comparison.json `
  --output-dir outputs/results/report-tables-test-v1.1
```

## T-159 acceptance checklist

- all 26 held-out clips were independently viewed to completion;
- only observable microsleep/yawn intervals were recorded in media time;
- every clip is explicitly marked reviewed, including zero-event clips;
- no detector output was used as reference truth;
- the draft and worklist were returned privately and were not committed;
- the maintainer successfully exports and hashes the final test annotation manifest;
- no held-out score was inspected before the validation configuration was frozen.

The limitations remain important: participant mapping is unavailable, so the study is
clip-disjoint rather than subject-disjoint, and current labels use a single-reviewer
workflow unless a second independent reviewer is added.
