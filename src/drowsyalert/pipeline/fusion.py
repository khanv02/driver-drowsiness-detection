"""Adaptive EAR calibration and multi-cue fusion rules for Method D."""

import math

from drowsyalert.models.ear import classify_ear
from drowsyalert.pipeline.decision import valid_temporal
from drowsyalert.types import (
    AlertState,
    Decision,
    ExtraFeatures,
    EyeObservation,
    EyeState,
    FaceObservation,
    TemporalFeatures,
)
from drowsyalert.utils.config import Config


class AdaptiveEARBackend:
    """Strictly causal online EAR calibrator + per-eye EMA smoother for fusion."""

    source = "landmark_ear"

    def __init__(
        self,
        base_threshold: float = 0.21,
        *,
        ratio: float = 0.55,
        min_threshold: float = 0.14,
        max_threshold: float = 0.25,
        ema_alpha: float = 0.5,
        min_calibration_samples: int = 25,
        max_calibration_samples: int = 250,
    ):
        for param in (base_threshold, ratio, min_threshold, max_threshold, ema_alpha):
            if isinstance(param, bool):
                raise ValueError("Numeric AdaptiveEARBackend parameters must not be bool")
        if not math.isfinite(base_threshold) or base_threshold <= 0:
            raise ValueError("base_threshold must be finite and greater than zero")
        if not math.isfinite(ratio) or not 0 < ratio < 1:
            raise ValueError("ratio must be in (0, 1)")
        if (
            not math.isfinite(min_threshold)
            or not math.isfinite(max_threshold)
            or min_threshold <= 0
            or min_threshold > max_threshold
        ):
            raise ValueError("Invalid min/max EAR threshold bounds")
        if not math.isfinite(ema_alpha) or not 0 < ema_alpha <= 1:
            raise ValueError("ema_alpha must be in (0, 1]")
        if (
            isinstance(min_calibration_samples, bool)
            or isinstance(max_calibration_samples, bool)
            or not isinstance(min_calibration_samples, int)
            or not isinstance(max_calibration_samples, int)
            or min_calibration_samples < 1
            or min_calibration_samples > max_calibration_samples
        ):
            raise ValueError("Invalid calibration sample bounds")

        self._base_threshold = float(base_threshold)
        self.threshold = float(base_threshold)
        self.ratio = float(ratio)
        self._low_threshold = min(float(min_threshold), float(base_threshold))
        self._high_threshold = max(float(max_threshold), float(base_threshold))
        self.ema_alpha = float(ema_alpha)
        self.min_calibration_samples = int(min_calibration_samples)
        self.max_calibration_samples = int(max_calibration_samples)
        self._open_samples: list[float] = []
        self._ema: tuple[float | None, float | None] = (None, None)

    def reset(self) -> None:
        """Reset adaptive EAR calibration and EMA state on manual live recalibration."""
        self.threshold = self._base_threshold
        self._open_samples.clear()
        self._ema = (None, None)

    def predict(self, observation: FaceObservation) -> EyeObservation:
        if not observation.valid:
            self._ema = (None, None)
            return EyeObservation(
                EyeState.UNKNOWN,
                source=self.source,
                reason=observation.reason or "Face unavailable",
            )
        if observation.ears is None or len(observation.ears) != 2:
            self._ema = (None, None)
            return EyeObservation(
                EyeState.UNKNOWN,
                source=self.source,
                reason="EAR unavailable",
            )

        ears = observation.ears
        inferred_valid = tuple(
            value is not None and math.isfinite(value) for value in ears
        )
        valid_flags = observation.eye_valid or inferred_valid
        valid_flags = tuple(
            flag and inferred
            for flag, inferred in zip(valid_flags, inferred_valid, strict=True)
        )

        # Strictly causal baseline from early valid frames; frozen once saturated
        # so prolonged later eye closures never pull the open-eye threshold down.
        if (
            all(valid_flags)
            and len(self._open_samples) < self.max_calibration_samples
        ):
            self._open_samples.append(0.5 * (float(ears[0]) + float(ears[1])))
            if len(self._open_samples) >= self.min_calibration_samples:
                ordered = sorted(self._open_samples)
                p80 = ordered[int(0.80 * (len(ordered) - 1))]
                self.threshold = min(
                    self._high_threshold,
                    max(self._low_threshold, p80 * self.ratio),
                )

        smoothed: list[float | None] = []
        for idx, (raw, is_valid) in enumerate(zip(ears, valid_flags, strict=True)):
            if not is_valid:
                smoothed.append(None)
                continue
            prev = self._ema[idx]
            val = float(raw)
            smoothed.append(
                val if prev is None else (self.ema_alpha * val + (1.0 - self.ema_alpha) * prev)
            )
        self._ema = (smoothed[0], smoothed[1])

        state, reason = classify_ear(self._ema, observation.eye_valid, self.threshold)
        return EyeObservation(state, source=self.source, reason=reason)


def _head_down_hit(
    extra: ExtraFeatures, min_seconds: float, min_pitch: float | None = None
) -> bool:
    """Return True when head-pose evidence is valid and meets pitch/duration thresholds."""
    if not extra.head_pose_valid or extra.head_down_seconds < min_seconds - 1e-9:
        return False
    if min_pitch is None:
        return True
    return extra.angles is not None and extra.angles[0] >= min_pitch


def _decide_eyes_unavailable(
    config: Config,
    extra: ExtraFeatures,
    *,
    severe_pitch: float,
    fallback_head_seconds: float,
) -> Decision:
    """Fall back to head-pose/yawn cues instead of discarding all evidence on eye occlusion."""
    yawn_hit = extra.yawn_valid and extra.yawns >= config.yawn_count
    head_fallback = (
        _head_down_hit(extra, fallback_head_seconds)
        or _head_down_hit(extra, config.head_down_seconds, severe_pitch)
        or (yawn_hit and _head_down_hit(extra, config.head_down_seconds))
    )
    if head_fallback:
        return Decision(AlertState.ALERT, "Head-down fallback (eyes unavailable)")
    if extra.head_pose_valid or extra.yawn_valid:
        return Decision(
            AlertState.UNKNOWN, "Eyes unavailable (monitoring head pose & yawns)"
        )
    return Decision(AlertState.UNKNOWN, "Eyes unavailable")


def decide_fusion(
    config: Config,
    state: EyeState,
    temporal: TemporalFeatures,
    extra: ExtraFeatures = ExtraFeatures(),
) -> Decision:
    """Combine eye closure, gated PERCLOS, yawns, and head-down cues with occlusion fallback."""
    severe_pitch = max(config.head_down_degrees + 8.0, 20.0)
    fallback_head_seconds = config.head_down_seconds * 2.0
    perclos_gate_seconds = config.closed_seconds * 0.55

    yawn_hit = extra.yawn_valid and extra.yawns >= config.yawn_count
    head_hit = _head_down_hit(extra, config.head_down_seconds)
    effective_closed_seconds = config.closed_seconds
    if head_hit:
        effective_closed_seconds = min(effective_closed_seconds, config.closed_seconds * 0.80)
    if yawn_hit:
        effective_closed_seconds = min(effective_closed_seconds, config.closed_seconds * 0.85)

    if state == EyeState.UNKNOWN:
        return _decide_eyes_unavailable(
            config,
            extra,
            severe_pitch=severe_pitch,
            fallback_head_seconds=fallback_head_seconds,
        )
    if not valid_temporal(temporal):
        return Decision(AlertState.UNKNOWN, "Invalid temporal evidence")
    if temporal.closed_seconds >= effective_closed_seconds - 1e-9:
        if head_hit and yawn_hit:
            reason = "Eye closure + yawns + head down"
        elif head_hit:
            reason = "Eye closure + head down"
        elif yawn_hit:
            reason = "Eye closure + yawns"
        else:
            reason = "Prolonged eye closure"
        return Decision(AlertState.ALERT, reason)
    if not temporal.ready:
        return Decision(AlertState.UNKNOWN, "Window warming up: insufficient valid coverage")
    if temporal.perclos is None:
        return Decision(AlertState.UNKNOWN, "PERCLOS unavailable")

    if temporal.perclos >= config.perclos_threshold and (
        temporal.closed_seconds >= perclos_gate_seconds - 1e-9 or head_hit
    ):
        return Decision(
            AlertState.ALERT,
            "High estimated PERCLOS + head down" if head_hit else "High estimated PERCLOS",
        )

    if temporal.perclos >= config.combined_perclos_threshold:
        if head_hit:
            return Decision(
                AlertState.ALERT,
                "PERCLOS + yawns + head down" if yawn_hit else "PERCLOS + head down",
            )
        if not extra.head_pose_valid:
            reason = (
                f"Head-pose evidence unavailable: {extra.head_pose_reason}"
                if extra.head_pose_reason
                else "Head-pose evidence unavailable"
            )
            return Decision(AlertState.UNKNOWN, reason)

    return Decision(AlertState.NORMAL, "All cues within normal range")
