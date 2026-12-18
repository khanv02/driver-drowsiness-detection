"""Composition root for camera/video, interchangeable eye backends and presentation."""

import csv
import logging
import time
from dataclasses import asdict, replace
from pathlib import Path

import cv2

from drowsyalert.detection.face import FaceDetector
from drowsyalert.experiments.records import (
    FRAME_FIELDS,
    build_run_record,
    finalize_run_record,
    write_run_record,
)
from drowsyalert.features.extra import ExtraTracker
from drowsyalert.features.temporal import TemporalTracker
from drowsyalert.models.ear import EARBackend
from drowsyalert.pipeline.alerts import AlertManager
from drowsyalert.pipeline.decision import DecisionEngine, method_metadata
from drowsyalert.pipeline.source import VideoSource
from drowsyalert.types import AlertState, EyeState
from drowsyalert.utils.config import Config
from drowsyalert.utils.files import file_sha256
from drowsyalert.utils.overlay import draw_overlay

LOGGER = logging.getLogger(__name__)
LOG_FIELDS = FRAME_FIELDS


def _audio_policy(mute: bool, video: Path | None) -> str:
    return "muted" if mute else ("replay_silent" if video is not None else "live")


class AlertRecovery:
    """Clear sticky rolling-window alerts in live mode after sustained awake recovery."""

    def __init__(self, recovery_seconds: float = 2.0, blink_tolerance_seconds: float = 0.4):
        self.recovery_seconds = float(recovery_seconds)
        self.blink_tolerance_seconds = float(blink_tolerance_seconds)
        self.in_alert = False
        self.awake_since: float | None = None

    def reset(self) -> None:
        self.in_alert = False
        self.awake_since = None

    def should_recover(
        self,
        timestamp: float,
        state: AlertState,
        eye_state: EyeState,
        closed_seconds: float,
        head_down: bool,
    ) -> bool:
        if state == AlertState.ALERT:
            self.in_alert = True
        elif state == AlertState.NORMAL:
            self.reset()
            return False
        if not self.in_alert:
            return False
        sustained_closure = (
            eye_state == EyeState.CLOSED and closed_seconds >= self.blink_tolerance_seconds - 1e-9
        )
        if head_down or eye_state == EyeState.UNKNOWN or sustained_closure:
            self.awake_since = None
            return False
        if eye_state == EyeState.OPEN:
            if self.awake_since is None:
                self.awake_since = timestamp
            elif timestamp - self.awake_since >= self.recovery_seconds - 1e-9:
                self.reset()
                return True
        return False


def _build_eye_backend(config: Config, backend: str, method: str = "perclos"):
    if backend == "cnn":
        from drowsyalert.models.eye_cnn import CNNBackend

        predictor = CNNBackend(
            config.resource(config.checkpoint),
            config.cnn_threshold,
            config.cnn_uncertainty_margin,
        )
        return (
            predictor,
            predictor.source,
            predictor.uncertainty_margin,
            predictor.checkpoint_sha256,
        )
    if method == "fusion":
        from drowsyalert.pipeline.fusion import AdaptiveEARBackend

        predictor = AdaptiveEARBackend(config.ear_threshold)
        return predictor, predictor.source, None, None
    return EARBackend(config.ear_threshold), "landmark_ear", None, None


def _build_frame_row(
    *,
    sample,
    method: str,
    resolved_method: dict,
    eye_threshold: float,
    eye_uncertainty_margin: float | None,
    checkpoint_sha256: str | None,
    face,
    eyes,
    temporal,
    extra,
    decision,
    elapsed: float,
) -> dict:
    row = dict(
        frame=sample.index,
        timestamp=sample.timestamp,
        input_kind=sample.source_kind,
        method=method,
        method_id=resolved_method["method_id"],
        auxiliary_cue=resolved_method["auxiliary_cue"],
        eye_source=eyes.source,
        eye_threshold=eye_threshold,
        eye_uncertainty_margin=eye_uncertainty_margin,
        checkpoint_sha256=checkpoint_sha256,
        valid=face.valid,
        observation_reason=face.reason,
        eye_state=eyes.state,
        eye_reason=eyes.reason,
        closed_seconds=temporal.closed_seconds,
        perclos=temporal.perclos,
        coverage=temporal.coverage,
        valid_seconds=temporal.valid_seconds,
        ready=temporal.ready,
        window_seconds=temporal.window_seconds,
        window_start=temporal.window_start,
        window_end=temporal.window_end,
        yawns=extra.yawns,
        mar=extra.mar,
        yawn_valid=extra.yawn_valid,
        yawn_event=extra.yawn_event,
        yawn_active_seconds=extra.yawn_active_seconds,
        yawn_reason=extra.yawn_reason,
        pitch=extra.angles[0] if extra.angles else None,
        head_down_seconds=extra.head_down_seconds,
        head_down=extra.head_down,
        head_pose_valid=extra.head_pose_valid,
        pose_reference_pitch=extra.pose_reference_pitch,
        head_pose_reason=extra.head_pose_reason,
        state=decision.state,
        reason=decision.reason,
        processing_ms=elapsed * 1000,
    )
    for prefix, values in (("ear", face.ears), ("p_closed", eyes.probabilities)):
        for side, value in zip(("left", "right"), values or (None, None)):
            row[f"{prefix}_{side}"] = value
    return row


def run(
    config: Config,
    *,
    camera: int = 0,
    video: Path | None = None,
    backend: str = "ear",
    method: str = "perclos",
    headless: bool = False,
    max_frames: int | None = None,
    log_path: Path | None = None,
    record_path: Path | None = None,
    dataset_id: str | None = None,
    split_id: str | None = None,
    random_seed: int | None = None,
    code_revision: str | None = None,
    mute: bool = False,
    source_id: str | None = None,
):
    (
        predictor,
        eye_source,
        eye_uncertainty_margin,
        checkpoint_sha256,
    ) = _build_eye_backend(config, backend, method)
    tracker = TemporalTracker(
        config.window_seconds,
        config.min_valid_seconds,
        config.min_coverage,
        config.max_gap_seconds,
        source=eye_source,
    )
    extra_tracker = ExtraTracker(config, method)
    engine = DecisionEngine(config, method)
    recovery = AlertRecovery(recovery_seconds=2.0)
    resolved_method = method_metadata(config, method, eye_source)
    audio_policy = _audio_policy(mute, video)
    # Video replay uses video time for features but is silent unless used live.
    audio = AlertManager(config.cooldown_seconds, enabled=not mute and video is None)
    source_kind = "video_media" if video is not None else "live_monotonic"
    source_hash = file_sha256(video) if video is not None else None
    source_id = source_id or (
        f"video:{source_hash[:16]}" if source_hash else f"camera:{camera}"
    )
    record = build_run_record(
        source_id=source_id,
        source_kind=source_kind,
        source_sha256=source_hash,
        method=resolved_method,
        resolved_config=asdict(config),
        model={
            "eye_source": eye_source,
            "eye_threshold": predictor.threshold,
            "eye_uncertainty_margin": eye_uncertainty_margin,
            "checkpoint_sha256": checkpoint_sha256,
            "face_model": Path(config.face_model).name,
        },
        audio={
            "enabled": not mute and video is None,
            "policy": audio_policy,
        },
        dataset_id=dataset_id,
        split_id=split_id,
        random_seed=random_seed,
        code_revision=code_revision,
    )
    log_file, writer, frame_count = None, None, 0
    record_frames = []
    caught_error = None
    audio_metadata = None
    started = time.perf_counter()
    try:
        if log_path:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            log_file = log_path.open("w", encoding="utf-8", newline="")
            writer = csv.DictWriter(log_file, LOG_FIELDS)
            writer.writeheader()
        with FaceDetector(config.resource(config.face_model)) as detector:
            with VideoSource(camera, video, config.width, config.height) as source:
                while max_frames is None or frame_count < max_frames:
                    sample = source.read()
                    if sample is None:
                        break
                    frame_start = time.perf_counter()
                    face = detector.detect(sample.image, sample.timestamp)
                    eyes = predictor.predict(face)
                    temporal = tracker.update(sample.timestamp, eyes.state)
                    height, width = sample.image.shape[:2]
                    extra = extra_tracker.update(face, sample.timestamp, width, height)
                    decision = engine.decide(eyes.state, temporal, extra)
                    if not headless and record_path is None and recovery.should_recover(
                        sample.timestamp,
                        decision.state,
                        eyes.state,
                        temporal.closed_seconds,
                        extra.head_down,
                    ):
                        tracker.clear_closed_history()
                        extra_tracker.reset_cues(reset_baseline=False)
                        temporal = replace(
                            temporal,
                            closed_seconds=0.0,
                            perclos=0.0 if temporal.perclos is not None else None,
                        )
                        extra = replace(
                            extra,
                            yawns=0,
                            yawn_event=False,
                            yawn_active_seconds=0.0,
                            head_down=False,
                            head_down_seconds=0.0,
                        )
                        decision = engine.decide(eyes.state, temporal, extra)
                    played = audio.update(decision.state, time.monotonic())
                    elapsed = time.perf_counter() - frame_start
                    fps = 1 / elapsed if elapsed else 0.0
                    if writer or record_path:
                        row = _build_frame_row(
                            sample=sample,
                            method=method,
                            resolved_method=resolved_method,
                            eye_threshold=predictor.threshold,
                            eye_uncertainty_margin=eye_uncertainty_margin,
                            checkpoint_sha256=checkpoint_sha256,
                            face=face,
                            eyes=eyes,
                            temporal=temporal,
                            extra=extra,
                            decision=decision,
                            elapsed=elapsed,
                        )
                        if writer:
                            writer.writerow(row)
                        if record_path:
                            record_frames.append(row)
                    if played or (decision.state == AlertState.ALERT and frame_count == 0):
                        LOGGER.info("Alert: %s", decision.reason)
                    if not headless:
                        cv2.imshow(
                            "DrowsyAlert",
                            draw_overlay(sample.image, face, eyes, temporal, extra, decision, fps),
                        )
                        delay = max(1, int(1000 / source.fps - elapsed * 1000)) if video else 1
                        key = cv2.waitKey(delay) & 0xFF
                        if key in (ord("q"), ord("Q"), 27):
                            break
                        if key in (ord("r"), ord("R")):
                            tracker.clear_closed_history()
                            extra_tracker.reset_cues(reset_baseline=True)
                            if hasattr(predictor, "reset"):
                                predictor.reset()
                            recovery.reset()
                            audio.stop()
                        if cv2.getWindowProperty("DrowsyAlert", cv2.WND_PROP_VISIBLE) < 1:
                            break
                    frame_count += 1
    except BaseException as error:
        caught_error = f"{type(error).__name__}: {error}"
        raise
    finally:
        audio.close()
        audio_metadata = audio.metadata()
        audio_metadata["policy"] = audio_policy
        if log_file:
            log_file.close()
        if not headless:
            cv2.destroyAllWindows()
        if record_path:
            elapsed_seconds = time.perf_counter() - started
            final_record = finalize_run_record(
                record,
                record_frames,
                status="error" if caught_error else "completed",
                wall_seconds=elapsed_seconds,
                audio=audio_metadata,
                error=caught_error,
            )
            try:
                write_run_record(record_path, final_record)
            except OSError:
                if caught_error is None:
                    raise
                LOGGER.exception("Could not write failed-run record to %s", record_path)
    seconds = time.perf_counter() - started
    return {
        "frames": frame_count,
        "wall_seconds": seconds,
        "fps": frame_count / seconds if seconds else 0,
        "input_kind": source_kind,
        "eye_source": eye_source,
        "eye_threshold": predictor.threshold,
        "eye_uncertainty_margin": eye_uncertainty_margin,
        "checkpoint_sha256": checkpoint_sha256,
        "method": method,
        "method_metadata": resolved_method,
        "run_id": record["run_id"],
        "provenance_complete": record["provenance_complete"],
        "missing_provenance": record["missing_provenance"],
        "record_path": str(record_path) if record_path else None,
        "audio": audio_metadata,
        "config": asdict(config),
    }
