import csv
import json
import math

import cv2
import numpy as np
import pytest

from drowsyalert.features.extra import POSE_INDICES, POSE_POINTS, CueTracker, ExtraTracker
from drowsyalert.features.temporal import TemporalTracker
from drowsyalert.main import build_parser
from drowsyalert.pipeline import realtime
from drowsyalert.pipeline.decision import DecisionEngine, method_metadata
from drowsyalert.pipeline.fusion import AdaptiveEARBackend
from drowsyalert.pipeline.source import FrameSample
from drowsyalert.types import (
    AlertState,
    ExtraFeatures,
    EyeState,
    FaceObservation,
    TemporalFeatures,
)
from drowsyalert.utils.config import Config


def _fusion_config(**overrides) -> Config:
    defaults = dict(
        ear_threshold=0.18,
        closed_seconds=2.0,
        window_seconds=60.0,
        min_valid_seconds=10.0,
        min_coverage=0.5,
        perclos_threshold=0.40,
        combined_perclos_threshold=0.15,
        yawn_threshold=0.35,
        yawn_seconds=1.5,
        yawn_count=2,
        head_pose_reference_degrees=0.0,
        head_down_degrees=12.0,
        head_down_seconds=1.0,
    )
    defaults.update(overrides)
    return Config(**defaults)


def _temporal(
    *,
    closed_seconds: float = 0.0,
    perclos: float | None = 0.05,
    coverage: float = 1.0,
    valid_seconds: float = 20.0,
    ready: bool = True,
) -> TemporalFeatures:
    return TemporalFeatures(
        closed_seconds=closed_seconds,
        perclos=perclos,
        coverage=coverage,
        valid_seconds=valid_seconds,
        ready=ready,
        continuous=True,
        source="landmark_ear",
        window_seconds=60.0,
    )


def _projected_face_with_mar(pitch_deg: float, mar_ratio: float) -> FaceObservation:
    camera = np.array([[640, 0, 320], [0, 640, 240], [0, 0, 1]], dtype=float)
    projected, _ = cv2.projectPoints(
        POSE_POINTS,
        np.array([math.radians(pitch_deg), 0.0, 0.0], dtype=float),
        np.array([0.0, 0.0, 1200.0], dtype=float),
        camera,
        np.zeros(4),
    )
    landmarks = np.zeros((468, 2), dtype=float)
    landmarks[list(POSE_INDICES)] = projected.reshape(-1, 2)
    left, right = landmarks[61], landmarks[291]
    width = float(np.linalg.norm(right - left))
    v = mar_ratio * width
    mid_x = 0.5 * (left[0] + right[0])
    mid_y = 0.5 * (left[1] + right[1])
    landmarks[82] = [mid_x - 10.0, mid_y - 0.5 * v]
    landmarks[87] = [mid_x - 10.0, mid_y + 0.5 * v]
    landmarks[312] = [mid_x + 10.0, mid_y - 0.5 * v]
    landmarks[317] = [mid_x + 10.0, mid_y + 0.5 * v]
    return FaceObservation(True, landmarks=landmarks)


def test_fusion_metadata_and_cli_support():
    config = _fusion_config()
    meta = method_metadata(config, "fusion", "landmark_ear")
    assert meta["method_id"] == "D"
    assert meta["auxiliary_cue"] == "yawn+head_pose"
    assert set(meta["auxiliary_settings"]) == {
        "yawn_threshold",
        "yawn_seconds",
        "yawn_count",
        "head_pose_reference_degrees",
        "head_down_degrees",
        "head_down_seconds",
    }
    args = build_parser().parse_args(["--method", "fusion"])
    assert args.method == "fusion"


def test_extra_tracker_fusion_tracks_yawns_and_head_pose_together():
    config = _fusion_config(head_pose_reference_degrees=None)
    tracker = ExtraTracker(config, "fusion")

    f0 = tracker.update(_projected_face_with_mar(0.0, 0.1), 1.0, 640, 480)
    assert f0.yawn_valid and f0.head_pose_valid
    assert f0.pose_reference_pitch is not None

    # Step <= 0.2s (within max_gap_seconds=0.25) across two yawns + sustained head down (+15 deg).
    for step in range(9):  # 1.2 -> 2.8 (1.6s yawn #1)
        res = tracker.update(
            _projected_face_with_mar(15.0, 0.5), round(1.2 + step * 0.2, 2), 640, 480
        )
    # Close mouth for one frame at 3.0s, then open for 1.6s yawn #2 (3.2 -> 4.8).
    tracker.update(_projected_face_with_mar(15.0, 0.1), 3.0, 640, 480)
    for step in range(9):
        res = tracker.update(
            _projected_face_with_mar(15.0, 0.5), round(3.2 + step * 0.2, 2), 640, 480
        )

    assert res.yawns >= 2
    assert res.head_down is True
    assert res.head_pose_valid is True
    assert res.yawn_valid is True
    assert res.angles is not None and res.angles[0] >= 14.0

    # Partial failure: NaN mouth vertical landmark drops yawn_valid while keeping head_pose_valid.
    bad_mouth = _projected_face_with_mar(15.0, 0.5)
    bad_mouth.landmarks[82, 0] = math.nan
    partial = tracker.update(bad_mouth, 5.0, 640, 480)
    assert partial.yawn_valid is False
    assert partial.head_pose_valid is True


def test_adaptive_ear_backend_calibration_freeze_and_ema():
    # Large-eyed driver (EAR ~ 0.42) adapts upward (~0.231) and detects drowsy EAR=0.20 as CLOSED.
    large = AdaptiveEARBackend(0.18, max_calibration_samples=30)
    assert large.threshold == 0.18
    for _ in range(30):
        obs = large.predict(FaceObservation(True, ears=(0.42, 0.42), eye_valid=(True, True)))
        assert obs.state == EyeState.OPEN
    calibrated_large = large.threshold
    assert math.isclose(calibrated_large, 0.42 * 0.55, rel_tol=1e-6)

    # Freeze after max_calibration_samples: prolonged closure must not lower the threshold.
    for _ in range(10):
        obs = large.predict(FaceObservation(True, ears=(0.05, 0.05), eye_valid=(True, True)))
    assert obs.state == EyeState.CLOSED
    assert large.threshold == calibrated_large

    # Drowsy EAR=0.20 (above fixed 0.18) still triggers CLOSED after settling EMA.
    for _ in range(5):
        drowsy = large.predict(FaceObservation(True, ears=(0.20, 0.20), eye_valid=(True, True)))
    assert drowsy.state == EyeState.CLOSED

    # Small-eyed driver (EAR ~ 0.26) adapts downward (~0.143), staying safely clamped >= 0.14.
    small = AdaptiveEARBackend(0.18, max_calibration_samples=30)
    for _ in range(30):
        small.predict(FaceObservation(True, ears=(0.26, 0.26), eye_valid=(True, True)))
    assert math.isclose(small.threshold, 0.26 * 0.55, rel_tol=1e-6)
    assert small.threshold >= 0.14

    # Ultra-narrow eyes clamp at min_threshold=0.14.
    ultra_small = AdaptiveEARBackend(0.18, max_calibration_samples=30)
    for _ in range(30):
        ultra_small.predict(FaceObservation(True, ears=(0.18, 0.18), eye_valid=(True, True)))
    assert ultra_small.threshold == 0.14

    # Single-frame noisy spike above threshold doesn't break CLOSED due to EMA smoothing.
    steady = AdaptiveEARBackend(0.18, min_calibration_samples=25, max_calibration_samples=25)
    for _ in range(25):
        steady.predict(FaceObservation(True, ears=(0.34, 0.34), eye_valid=(True, True)))
    assert math.isclose(steady.threshold, 0.34 * 0.55, rel_tol=1e-6)
    for _ in range(6):
        steady.predict(FaceObservation(True, ears=(0.10, 0.10), eye_valid=(True, True)))
    spike = steady.predict(FaceObservation(True, ears=(0.22, 0.22), eye_valid=(True, True)))
    assert spike.state == EyeState.CLOSED
    assert math.isclose(steady._ema[0], 0.16, abs_tol=0.01)

    # Invalid observation resets EMA and yields UNKNOWN.
    lost = steady.predict(FaceObservation(False, "No face"))
    assert lost.state == EyeState.UNKNOWN
    assert steady._ema == (None, None)


def test_fusion_eye_occlusion_fallback_and_unknown_guard():
    engine = DecisionEngine(_fusion_config(), "fusion")

    # Normal head when eyes unavailable -> UNKNOWN (never NORMAL).
    unknown_res = engine.decide(
        EyeState.UNKNOWN,
        _temporal(ready=False, perclos=None),
        ExtraFeatures(head_pose_valid=True, head_down_seconds=0.3, angles=(5.0, 0.0, 0.0)),
    )
    assert unknown_res.state == AlertState.UNKNOWN
    assert "monitoring" in unknown_res.reason

    # Sustained head-down fallback while eyes occluded -> ALERT.
    fallback_sustained = engine.decide(
        EyeState.UNKNOWN,
        _temporal(ready=False, perclos=None),
        ExtraFeatures(head_pose_valid=True, head_down_seconds=2.0, angles=(14.0, 0.0, 0.0)),
    )
    assert fallback_sustained.state == AlertState.ALERT
    assert "fallback" in fallback_sustained.reason.lower()

    # Severe pitch (>= max(12+8, 20) = 20 deg) for head_down_seconds (1.0s) while occluded -> ALERT.
    fallback_severe = engine.decide(
        EyeState.UNKNOWN,
        _temporal(ready=False, perclos=None),
        ExtraFeatures(head_pose_valid=True, head_down_seconds=1.0, angles=(20.5, 0.0, 0.0)),
    )
    assert fallback_severe.state == AlertState.ALERT

    # Yawns + head-down while eyes occluded -> ALERT.
    fallback_cross = engine.decide(
        EyeState.UNKNOWN,
        _temporal(ready=False, perclos=None),
        ExtraFeatures(
            yawn_valid=True,
            yawns=2,
            head_pose_valid=True,
            head_down_seconds=1.0,
            angles=(13.0, 0.0, 0.0),
        ),
    )
    assert fallback_cross.state == AlertState.ALERT


def test_fusion_cross_cue_and_combined_band_decisions():
    engine = DecisionEngine(_fusion_config(), "fusion")

    # Yawn boost: 1.7s closure (>= 0.85 * 2.0) + yawns -> ALERT, without yawns -> NORMAL.
    yawn_boost = engine.decide(
        EyeState.CLOSED,
        _temporal(closed_seconds=1.7, perclos=0.10),
        ExtraFeatures(yawn_valid=True, yawns=2, head_pose_valid=True, head_down_seconds=0.0),
    )
    assert yawn_boost.state == AlertState.ALERT
    assert yawn_boost.reason == "Eye closure + yawns"

    no_yawn_same_closure = engine.decide(
        EyeState.CLOSED,
        _temporal(closed_seconds=1.7, perclos=0.10),
        ExtraFeatures(yawn_valid=True, yawns=0, head_pose_valid=True, head_down_seconds=0.0),
    )
    assert no_yawn_same_closure.state == AlertState.NORMAL

    # Head-down boost: 1.6s closure (>= 0.80 * 2.0) + head-down -> ALERT.
    head_boost = engine.decide(
        EyeState.CLOSED,
        _temporal(closed_seconds=1.6, perclos=0.10),
        ExtraFeatures(yawn_valid=True, yawns=0, head_pose_valid=True, head_down_seconds=1.0),
    )
    assert head_boost.state == AlertState.ALERT
    assert head_boost.reason == "Eye closure + head down"

    # Active-cue gated PERCLOS: blocks open-eye ghost chirps when closed_seconds=0 and no head-down.
    open_recovery = engine.decide(
        EyeState.OPEN,
        _temporal(closed_seconds=0.0, perclos=0.45),
        ExtraFeatures(yawn_valid=True, yawns=2, head_pose_valid=True, head_down_seconds=0.0),
    )
    assert open_recovery.state == AlertState.NORMAL

    perclos_with_closure = engine.decide(
        EyeState.CLOSED,
        _temporal(closed_seconds=1.1, perclos=0.45),
        ExtraFeatures(yawn_valid=True, yawns=0, head_pose_valid=True, head_down_seconds=0.0),
    )
    assert perclos_with_closure.state == AlertState.ALERT
    assert perclos_with_closure.reason == "High estimated PERCLOS"

    perclos_with_head = engine.decide(
        EyeState.OPEN,
        _temporal(closed_seconds=0.0, perclos=0.45),
        ExtraFeatures(yawn_valid=True, yawns=0, head_pose_valid=True, head_down_seconds=1.0),
    )
    assert perclos_with_head.state == AlertState.ALERT
    assert perclos_with_head.reason == "High estimated PERCLOS + head down"

    # Combined PERCLOS band (0.20 in [0.15, 0.40)): requires head_hit, avoids yawn-only FP.
    both_hit = engine.decide(
        EyeState.OPEN,
        _temporal(perclos=0.20),
        ExtraFeatures(
            yawn_valid=True,
            yawns=2,
            head_pose_valid=True,
            head_down_seconds=1.0,
            angles=(13.0, 0.0, 0.0),
        ),
    )
    assert both_hit.state == AlertState.ALERT
    assert both_hit.reason == "PERCLOS + yawns + head down"

    head_only = engine.decide(
        EyeState.OPEN,
        _temporal(perclos=0.20),
        ExtraFeatures(yawn_valid=False, head_pose_valid=True, head_down_seconds=1.0),
    )
    assert head_only.state == AlertState.ALERT
    assert head_only.reason == "PERCLOS + head down"

    yawn_only_open = engine.decide(
        EyeState.OPEN,
        _temporal(perclos=0.20),
        ExtraFeatures(yawn_valid=True, yawns=2, head_pose_valid=True, head_down_seconds=0.0),
    )
    assert yawn_only_open.state == AlertState.NORMAL

    both_invalid = engine.decide(
        EyeState.OPEN,
        _temporal(perclos=0.20),
        ExtraFeatures(yawn_valid=False, head_pose_valid=False),
    )
    assert both_invalid.state == AlertState.UNKNOWN

    head_invalid_yawn_valid = engine.decide(
        EyeState.OPEN,
        _temporal(perclos=0.20),
        ExtraFeatures(
            yawn_valid=True,
            yawns=2,
            head_pose_valid=False,
            head_pose_reason="Head pose unavailable",
        ),
    )
    assert head_invalid_yawn_valid.state == AlertState.UNKNOWN
    assert "Head-pose evidence unavailable" in head_invalid_yawn_valid.reason


def test_realtime_fusion_uses_adaptive_ear_and_logs_threshold(monkeypatch, tmp_path):
    frame = np.zeros((20, 20, 3), dtype=np.uint8)

    class OpenEyeSource:
        source_kind = "video_media"
        fps = 25.0

        def __init__(self, *_args, **_kwargs):
            self.samples = iter(
                [
                    FrameSample(i, round(i * 0.04, 3), frame.copy(), self.source_kind)
                    for i in range(30)
                ]
            )

        def read(self):
            return next(self.samples, None)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

    class OpenEyeDetector:
        def __init__(self, *_args, **_kwargs):
            self.obs = iter(
                [
                    FaceObservation(True, ears=(0.42, 0.42), eye_valid=(True, True))
                    for _ in range(30)
                ]
            )

        def detect(self, _frame, _timestamp):
            return next(self.obs)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

    class SilentAlert:
        def __init__(self, _cooldown, *, enabled):
            self.enabled = enabled

        def update(self, *_):
            return False

        def close(self):
            return None

        def metadata(self):
            return {
                "enabled": self.enabled,
                "available": False,
                "alert_active": False,
                "playing": False,
                "play_count": 0,
                "failure_count": 0,
                "last_error": None,
                "cooldown_seconds": 5.0,
                "sound": "fake.wav",
            }

    monkeypatch.setattr(realtime, "VideoSource", OpenEyeSource)
    monkeypatch.setattr(realtime, "FaceDetector", OpenEyeDetector)
    monkeypatch.setattr(realtime, "AlertManager", SilentAlert)

    video = tmp_path / "open.mp4"
    video.touch()
    config = _fusion_config()

    fusion_log = tmp_path / "fusion.csv"
    fusion_res = realtime.run(
        config, video=video, method="fusion", headless=True, log_path=fusion_log
    )
    with fusion_log.open(newline="", encoding="utf-8") as handle:
        fusion_rows = list(csv.DictReader(handle))

    assert fusion_rows[-1]["method_id"] == "D"
    assert float(fusion_rows[0]["eye_threshold"]) == 0.18
    assert math.isclose(float(fusion_rows[-1]["eye_threshold"]), 0.42 * 0.55, rel_tol=1e-6)
    assert math.isclose(fusion_res["eye_threshold"], 0.42 * 0.55, rel_tol=1e-6)

    base_log = tmp_path / "perclos.csv"
    base_res = realtime.run(
        config, video=video, method="perclos", headless=True, log_path=base_log
    )
    with base_log.open(newline="", encoding="utf-8") as handle:
        base_rows = list(csv.DictReader(handle))
    assert float(base_rows[-1]["eye_threshold"]) == 0.18
    assert base_res["eye_threshold"] == 0.18


def test_adaptive_ear_backend_rejects_bool_and_non_int_bounds():
    with pytest.raises(ValueError, match="bool"):
        AdaptiveEARBackend(base_threshold=True)
    with pytest.raises(ValueError, match="calibration"):
        AdaptiveEARBackend(min_calibration_samples=True)
    with pytest.raises(ValueError, match="calibration"):
        AdaptiveEARBackend(min_calibration_samples=2.5)  # type: ignore[arg-type]


def test_cue_tracker_rejects_non_finite_mar_and_relative_pitch():
    cues = CueTracker(_fusion_config(), "fusion")
    res = cues.update(1.0, valid=True, mar=math.nan, relative_pitch=math.nan)
    assert res.yawn_valid is False
    assert res.head_pose_valid is False
    assert res.mar is None


def test_temporal_clear_closed_history_resets_perclos_without_warmup():
    tracker = TemporalTracker(window=10.0, min_valid=1.0, min_coverage=0.5, max_gap=0.5)
    for step in range(11):
        tracker.update(step * 0.2, EyeState.OPEN)
    for step in range(11, 21):
        res = tracker.update(step * 0.2, EyeState.CLOSED)
    assert res.ready is True and res.perclos == pytest.approx(0.45)

    tracker.clear_closed_history()
    recovered = tracker.update(4.2, EyeState.OPEN)
    assert recovered.ready is True
    assert recovered.coverage == pytest.approx(1.0)
    assert recovered.closed_seconds == 0.0
    assert recovered.perclos == 0.0


def test_live_alert_auto_recovers_to_normal_and_r_key_resets(monkeypatch, tmp_path):
    frame = np.zeros((20, 20, 3), dtype=np.uint8)
    ears_seq = (
        [(0.30, 0.30)] * 21  # t=0.0..2.0 (warm-up)
        + [(0.05, 0.05)] * 35  # t=2.1..5.5 (prolonged closure + high PERCLOS)
        + [(0.30, 0.30)] * 30  # t=5.6..8.5 (sustained open eyes)
    )

    class ScriptedSource:
        source_kind = "live_monotonic"
        fps = 10.0

        def __init__(self, *_args, **_kwargs):
            self.samples = iter(
                [
                    FrameSample(i, round(i * 0.1, 2), frame.copy(), self.source_kind)
                    for i in range(len(ears_seq))
                ]
            )

        def read(self):
            return next(self.samples, None)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

    class ScriptedDetector:
        def __init__(self, *_args, **_kwargs):
            self.obs = iter(
                [FaceObservation(True, ears=ear, eye_valid=(True, True)) for ear in ears_seq]
            )

        def detect(self, _frame, _timestamp):
            return next(self.obs)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

    class StopCountingAlert:
        instances = []

        def __init__(self, _cooldown, *, enabled):
            self.enabled = enabled
            self.stop_calls = 0
            self.instances.append(self)

        def update(self, *_):
            return False

        def stop(self):
            self.stop_calls += 1

        def close(self):
            return None

        def metadata(self):
            return {
                "enabled": self.enabled,
                "available": False,
                "alert_active": False,
                "playing": False,
                "play_count": 0,
                "failure_count": 0,
                "last_error": None,
                "cooldown_seconds": 5.0,
                "sound": "fake.wav",
            }

    config = Config(
        ear_threshold=0.18,
        closed_seconds=2.0,
        window_seconds=60.0,
        min_valid_seconds=2.0,
        min_coverage=0.5,
        perclos_threshold=0.40,
        max_gap_seconds=0.5,
    )
    monkeypatch.setattr(realtime, "VideoSource", ScriptedSource)
    monkeypatch.setattr(realtime, "FaceDetector", ScriptedDetector)
    monkeypatch.setattr(realtime, "AlertManager", StopCountingAlert)
    monkeypatch.setattr(realtime.cv2, "imshow", lambda *_args: None)
    monkeypatch.setattr(realtime.cv2, "getWindowProperty", lambda *_args: 1.0)
    monkeypatch.setattr(realtime.cv2, "destroyAllWindows", lambda: None)
    monkeypatch.setattr(realtime.cv2, "waitKey", lambda *_args: -1)

    auto_log = tmp_path / "auto_recovery.csv"
    realtime.run(config, method="perclos", headless=False, mute=True, log_path=auto_log)
    with auto_log.open(newline="", encoding="utf-8") as handle:
        auto_rows = list(csv.DictReader(handle))

    # Still ALERT on early open frames (t=5.6..7.5), then recovers to NORMAL at t=7.6s.
    assert auto_rows[55]["state"] == "ALERT"
    assert auto_rows[56]["state"] == "ALERT"
    assert auto_rows[76]["state"] == "NORMAL"
    assert auto_rows[-1]["state"] == "NORMAL"

    # Scenario B: pressing 'r' resets immediately before 2s auto-recovery elapses.
    wait_calls = {"count": 0}

    def wait_with_r(_delay):
        idx = wait_calls["count"]
        wait_calls["count"] += 1
        return ord("r") if idx == 56 else -1

    monkeypatch.setattr(realtime.cv2, "waitKey", wait_with_r)
    manual_log = tmp_path / "manual_reset.csv"
    realtime.run(config, method="perclos", headless=False, mute=True, log_path=manual_log)
    with manual_log.open(newline="", encoding="utf-8") as handle:
        manual_rows = list(csv.DictReader(handle))

    assert StopCountingAlert.instances[-1].stop_calls >= 1
    assert manual_rows[55]["state"] == "ALERT"
    assert manual_rows[57]["state"] == "NORMAL"

    # Scenario C: --record disables live auto-recovery so JSON stays replay-faithful.
    monkeypatch.setattr(realtime.cv2, "waitKey", lambda *_args: -1)
    record_path = tmp_path / "rec.json"
    realtime.run(
        config,
        method="perclos",
        headless=False,
        mute=True,
        record_path=record_path,
    )
    recorded = json.loads(record_path.read_text(encoding="utf-8"))
    assert recorded["frames"][76]["state"] == "ALERT"
    assert recorded["frames"][-1]["state"] == "ALERT"


def test_alert_recovery_ignores_short_blinks_and_cancels_on_sustained_closure():
    recovery = realtime.AlertRecovery(recovery_seconds=2.0, blink_tolerance_seconds=0.4)
    assert recovery.should_recover(0.0, AlertState.ALERT, EyeState.CLOSED, 2.0, False) is False
    # Eyes reopen -> starts recovery clock at t=0.5s.
    assert recovery.should_recover(0.5, AlertState.ALERT, EyeState.OPEN, 0.0, False) is False
    # Short normal blink (0.2s < 0.4s) preserves recovery timer.
    assert recovery.should_recover(1.5, AlertState.ALERT, EyeState.CLOSED, 0.2, False) is False
    assert recovery.should_recover(2.5, AlertState.ALERT, EyeState.OPEN, 0.0, False) is True

    # Sustained eye closure (>= 0.4s) cancels recovery clock.
    recovery.reset()
    recovery.should_recover(0.0, AlertState.ALERT, EyeState.CLOSED, 2.0, False)
    recovery.should_recover(0.5, AlertState.ALERT, EyeState.OPEN, 0.0, False)
    assert recovery.should_recover(1.5, AlertState.ALERT, EyeState.CLOSED, 0.5, False) is False
    assert recovery.should_recover(2.5, AlertState.ALERT, EyeState.OPEN, 0.0, False) is False
    assert recovery.should_recover(3.5, AlertState.ALERT, EyeState.OPEN, 0.0, False) is False
    assert recovery.should_recover(4.5, AlertState.ALERT, EyeState.OPEN, 0.0, False) is True


def test_adaptive_ear_backend_handles_malformed_ears_tuple():
    backend = AdaptiveEARBackend(0.18)
    obs = backend.predict(FaceObservation(True, ears=(0.3,)))  # type: ignore[arg-type]
    assert obs.state == EyeState.UNKNOWN
    assert "unavailable" in obs.reason.lower()


def test_r_key_in_fusion_resets_adaptive_ear_and_recaptures_head_baseline(monkeypatch, tmp_path):
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    base_face = _projected_face_with_mar(15.0, 0.1)

    class PoseSource:
        source_kind = "live_monotonic"
        fps = 25.0

        def __init__(self, *_args, **_kwargs):
            self.samples = iter(
                [
                    FrameSample(i, round(i * 0.04, 3), frame.copy(), self.source_kind)
                    for i in range(34)
                ]
            )

        def read(self):
            return next(self.samples, None)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

    class PoseDetector:
        def __init__(self, *_args, **_kwargs):
            self.obs = iter(
                [
                    FaceObservation(
                        True,
                        landmarks=base_face.landmarks.copy(),
                        ears=(0.42, 0.42),
                        eye_valid=(True, True),
                    )
                    for _ in range(34)
                ]
            )

        def detect(self, _frame, _timestamp):
            return next(self.obs)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

    class SilentAlert:
        def __init__(self, _cooldown, *, enabled):
            self.enabled = enabled

        def update(self, *_):
            return False

        def stop(self):
            return None

        def close(self):
            return None

        def metadata(self):
            return {
                "enabled": self.enabled,
                "available": False,
                "alert_active": False,
                "playing": False,
                "play_count": 0,
                "failure_count": 0,
                "last_error": None,
                "cooldown_seconds": 5.0,
                "sound": "fake.wav",
            }

    wait_calls = {"count": 0}

    def wait_with_r(_delay):
        idx = wait_calls["count"]
        wait_calls["count"] += 1
        return ord("r") if idx == 30 else -1

    monkeypatch.setattr(realtime, "VideoSource", PoseSource)
    monkeypatch.setattr(realtime, "FaceDetector", PoseDetector)
    monkeypatch.setattr(realtime, "AlertManager", SilentAlert)
    monkeypatch.setattr(realtime.cv2, "imshow", lambda *_args: None)
    monkeypatch.setattr(realtime.cv2, "getWindowProperty", lambda *_args: 1.0)
    monkeypatch.setattr(realtime.cv2, "destroyAllWindows", lambda: None)
    monkeypatch.setattr(realtime.cv2, "waitKey", wait_with_r)

    config = _fusion_config(head_pose_reference_degrees=0.0)
    log_path = tmp_path / "fusion_r.csv"
    realtime.run(config, method="fusion", headless=False, mute=True, log_path=log_path)
    with log_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    # Frame 30 ran before 'r' was pressed -> threshold was adapted (~0.231) and pitch ~15 deg.
    assert math.isclose(float(rows[30]["eye_threshold"]), 0.42 * 0.55, rel_tol=1e-6)
    assert float(rows[30]["pose_reference_pitch"]) == 0.0
    # Frame 31 runs immediately after 'r' -> threshold resets to 0.18, baseline recaptures ~15 deg.
    assert float(rows[31]["eye_threshold"]) == 0.18
    assert float(rows[31]["pose_reference_pitch"]) == pytest.approx(15.0, abs=0.2)
    assert float(rows[31]["pitch"]) == pytest.approx(0.0, abs=0.2)
