# DrowsyAlert Activity Log

This is a project-documentation log of reviewed artifacts and repository changes. It is
not a personal browsing history or a record of activity outside this repository.

## 2026-12-18 - Held-out NITYMED evaluation v1.2, Phase 7 export, and post-G6 docs sync

**Reviewed**

- `configs/evaluation-v1.1.yaml` (frozen header), `outputs/results/nitymed-test-v1.2/comparison.json`, `outputs/results/report-tables-v1.2/*`
- `docs/{en,vi}/research/evaluation-protocol.md`, `docs/{en,vi}/research/heldout-evaluation-v1.2.md`, `docs/{en,vi}/project/{verification,requirement-coverage}.md`, `README.md`, `README.vi.md`

**Changes recorded**

- Froze `configs/evaluation-v1.1.yaml` (`T-158`, `cfg-2968adb87a17c8fd`, file SHA-256 `4b945e494cf544f0af31d047603d88519b3bd823726e0193f4b30eff65a845ba`) by project owner on 2026-12-18 and adopted Protocol Amendment v1.2 (`drowsyalert-video-eval-v1.2`) disclosing `ai_visual_blind_review` (`adjudication="not_applicable"`, strictly blind to detector outputs — not independent human review) for the 26 held-out test clips while retaining `independent_human_review` (`single_reviewer`) on the 12 validation clips.
- Annotated (`T-159`/`T-139`/`T-024`) the 26 held-out clips (`159` events across `25/26` clips: `108` `microsleep`, `51` `yawn`; `test-annotations-v1.2-ai-blind.csv` SHA-256 `fa6860b70d639f00aae34baeae64a54a44e29d8c92b428dea7d62e7efd43b77f`) and executed the single one-way held-out A/B/C comparison (`T-149`/`T-027`, `78/78` runs, `0` failures, `comparison.json` SHA-256 `93d47c451d2d300c5471a128c3ca6d83b0cdbf614e79b882e3790a6a7038f5a5`): primary system Accuracy `0.7476` (A), `0.7209` (B), `0.7472` (C) at `0.8525` coverage (`8.40`/`14.70`/`16.79` FA/valid-h, `1.624 s` A/B and `1.524 s` C mean latency).
- Exported report tables (`T-170`) under `outputs/results/report-tables-v1.2/`, added bilingual `heldout-evaluation-v1.2.md`, reconciled `evaluation-protocol.md`, `verification.md`, `requirement-coverage.md` (`T-167`), `README.md`, `README.vi.md` (`T-168`/`T-169`), and updated task indexes to `177` task IDs, `175` complete, `2` open (`T-018` broken webcam hardware and `T-031` 35–45p report + slides).

**Verification status**

- `uv run ruff check src scripts demo tests` passed (`All checks passed!`).
- `.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q` passed `244` tests (`35.57s`).
- `uv build` built `dist/drowsyalert-0.2.0.tar.gz` and `dist/drowsyalert-0.2.0-py3-none-any.whl` (`T-165`).
- `T-018` (hardware) and `T-031` (report/slides) remain honestly open.

## 2026-12-17 - Phase 6 validation sweep, Phase 7 prep, cleanup, and bilingual doc sync

**Reviewed**

- `configs/evaluation-v1.1.yaml`, `src/drowsyalert/experiments/export.py`, `scripts/export_report_tables.py`
- `docs/en/research/validation-evaluation-v1.1.md`, `docs/en/project/requirement-coverage.md`, and all `README`/`docs/` EN/VI pairs

**Changes recorded**

- Completed the 288-candidate validation replay sweep (`T-157`/`T-158` candidate `configs/evaluation-v1.1.yaml`, `cfg-fdfceb765c2df9b0`) and deterministic validation pilot verification (`T-148`: `coverage=0.8602`, `sys_acc=0.4714` A/C and `0.4555` B, `latency=1.608 s`).
- Added deterministic report table exporters (`T-170`: `experiments/export.py`, `scripts/export_report_tables.py`, `tests/test_result_export.py`) and bilingual requirement-to-evidence traceability (`T-166`: `requirement-coverage.md`).
- Cleaned unused repository files (`LICENSE`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `requirements.txt`, `notebooks/`, `demo/assets/`, `docs/en/reference/`, `docs/*/archive/`), added `/specs/` to `.gitignore`, deleted redundant VI task duplicates, and synchronized all EN/VI docs and concise `README.md`/`README.vi.md` guides.
- Refreshed English/Vietnamese task indexes to `177` task IDs, `161` complete, and `16` open (`T-148`, `T-166`, `T-170` marked complete; `T-158` freeze, `T-159`, final `T-139`, `T-149`, `T-018` webcam hardware, and `T-031` report/slides remain open).

**Verification status**

- `uv run ruff check src scripts demo tests` passed (`All checks passed!`).
- `.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q` passed `242` tests across `26` files before the final docs-only sync.
- Attempted live camera `0` GUI check (`T-018`), which exited cleanly (`frames: 7504`, `play_count: 0`) because the laptop webcam hardware is broken; `T-018` stays open/blocked on hardware.
- No held-out NITYMED test clips were scored or inspected.

## 2026-12-05 - Non-behavioral refactor consolidation

**Reviewed**

- `src/drowsyalert/features/extra.py`, `experiments/replay.py`, `models/ear.py`, and the
  affected record, evaluation, batch, and annotation modules
- Constitution Principle II and the repository maintenance rules in `AGENTS.md`

**Changes recorded**

- Added one `CueTracker` for yawn/head-down timing shared by live landmark extraction and
  stored-frame replay; removed the replay-only duplicate state machine.
- Added `classify_ear` as the single bilateral EAR rule used by `EARBackend` and replay.
- Added `write_json` and `utils/files.py:file_sha256`; replaced five JSON writers and five
  hash copies.
- Collapsed annotation CSV read/write boilerplate, shared `resolve_device`, and deleted the
  empty unreferenced `scripts/manual/facial_landmask.py`.
- Marked T-172–T-177 complete and refreshed the English/Vietnamese status indexes to 177
  task IDs, 158 complete, and 19 open.

**Verification status**

- `uv run ruff check src scripts demo tests` passed.
- `uv run python -m pytest -q` passed 228 tests (226 before the two new regression guards).
- Replayed the stored validation clip `P1042751_720` for A/B/C with the frozen plan
  configuration: 3,215 frames per method and zero field differences from the stored
  records.
- Source diff is net -96 lines; tests add 34 lines; overall tracked diff is -7 lines
  including task records and docs.
- No runtime behavior, CLI option, configuration value, or experiment-record schema was
  changed intentionally. Malformed non-finite values that could not be written as valid
  JSON are now rejected explicitly.
- `uv run pytest` still fails with the environment trampoline error; tests ran through
  `python -m pytest`.
- No held-out data, webcam, audio, or hardware acceptance was used or claimed.

## 2026-11-01 - Validation replay and bounded sweep

**Reviewed**

- `src/drowsyalert/experiments/batch.py`, `evaluation.py`, `records.py`, and `replay.py`
- Stored validation batch plan, run records, annotations, and the v1.1 comparison
- `docs/en/guides/evaluation-execution.md` and its Vietnamese counterpart

**Changes recorded**

- Added deterministic validation-only replay that recomputes eye, temporal, yawn,
  head-pose, and decision states from stored frame observations without rerunning the
  face landmarker or reading video.
- Added a bounded configuration grid, per-candidate A/B/C metrics, configuration hashes,
  and a validation-only guard that rejects test plans and test annotations.
- Added `scripts/replay_validation_sweep.py`, `load_batch_plan`, and focused replay tests.
- Marked T-157 complete and refreshed the English/Vietnamese status indexes to 171 task
  IDs, 152 complete, and 19 open.

**Verification status**

- Replaying the stored validation records with the frozen v1.1 configuration reproduced
  the stored A/B/C comparison exactly: TP 5, FP 28, FN 14, F1 0.19230769230769232,
  coverage 0.629932320265611, and mean latency 2.904000000000001 seconds for A, B, and C.
- `python -m pytest tests/test_experiment_replay.py tests/test_experiments.py -q` passed
  (16 tests).
- `python -m ruff check src scripts demo tests` passed.
- `uv run` failed in this environment with a trampoline path error, so the checks were run
  through the repository virtual environment directly.
- This work is validation-only. No held-out test result, frozen final configuration, or
  report/slide claim was produced.

## 2026-10-27 - Status reconciliation

**Reviewed**

- `.specify/memory/constitution.md`
- `specs/001-drowsyalert/spec.md`, `plan.md`, `tasks.md`, and `decisions.md`
- `docs/en/research/evaluation-protocol.md` and `docs/en/research/validation-evaluation-v1.1.md`
- `docs/en/project/verification.md`, `docs/en/project/phase6-team-handoff.md`, both dataset cards, and `README.md`
- Current Git branch and working-tree status

**Changes recorded**

- Reconciled SPEC open-question statuses and PLAN/TASKS readiness with the approved
  NITYMED Protocol v1.1 and current Phase 6 evaluation status. Requirement behavior was
  not changed.
- Corrected stale data-readiness text in the plan and dataset cards; separated approved
  source/protocol choices from annotation and held-out evidence still pending.
- Reconciled G0-05 through G0-09 decision statuses with the completed CEW evaluation,
  approved NITYMED protocol, remaining threshold work, and deferred volunteer collection.
- Removed the unrelated T-018 physical webcam/audio dependency from T-022. Marked T-022
  complete based on completed T-119-T-122 work; kept manual hardware acceptance open as
  T-018.
- Updated the G5, Phase 6, and task-count summaries. Current canonical checklist count:
  160 task IDs, 147 complete, 13 open.
- Added English and Vietnamese task-status indices under this folder. The canonical task
  definitions and acceptance criteria remain in `specs/001-drowsyalert/tasks.md`.
- Updated the root README to report G5 software acceptance, Phase 6 open work, and links
  to the task indices and activity log.
- Clarified the system-Accuracy bin rule after review: one-second width and stride with
  no neighboring-bin overlap; 0.50 is the separate within-bin occupancy threshold.

**Verification status**

- Checked that the bilingual status indices contain the same 160 IDs and match the
  canonical checkbox state.
- `git diff --check` passed.
- No application tests were run; this change updates project documentation and task
  status only. Physical webcam/audio acceptance and held-out A/B/C evaluation remain
  unverified/open.
- Review clarification was checked across Protocol §7, metric documentation, SPEC OQ-004,
  and decision G0-07; no evaluation code or scoring results changed.
