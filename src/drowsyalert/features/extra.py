"""Yawn events and relative head pose, independent of display and alerts."""

import math
from collections import deque
from dataclasses import replace

import cv2
import numpy as np

from drowsyalert.features.geometry import mouth_aspect_ratio
from drowsyalert.types import ExtraFeatures, FaceObservation
from drowsyalert.utils.config import Config

POSE_INDICES = (1, 152, 33, 263, 61, 291)
# Canonical face: x right, y down, z backwards from the nose; arbitrary common units.
POSE_POINTS = np.array(
    [
        (0, 0, 0),
        (0, 330, 65),
        (-225, -170, 135),
        (225, -170, 135),
        (-150, 150, 125),
        (150, 150, 125),
    ],
    dtype=np.float64,
)


def estimate_pose(points: np.ndarray, width: int, height: int):
    points = np.asarray(points, dtype=float)
    if points.ndim != 2 or points.shape[0] <= max(POSE_INDICES) or points.shape[1] != 2:
        raise ValueError("Pose estimation requires the configured 2D face landmarks")
    if not np.isfinite(points[list(POSE_INDICES)]).all():
        raise ValueError("Pose estimation requires finite landmarks")
    if width <= 0 or height <= 0:
        raise ValueError("Pose estimation requires positive frame dimensions")
    camera = np.array([[width, 0, width / 2], [0, width, height / 2], [0, 0, 1]], dtype=np.float64)
    success, rotation, _ = cv2.solvePnP(
        POSE_POINTS,
        points[list(POSE_INDICES)],
        camera,
        np.zeros(4),
        flags=cv2.SOLVEPNP_ITERATIVE,
    )
    if not success:
        return None
    matrix, _ = cv2.Rodrigues(rotation)
    return tuple(float(value) for value in cv2.RQDecomp3x3(matrix)[0])


class CueTracker:
    """Yawn/head-down duration state shared by live landmarks and stored replay frames."""

    def __init__(self, config: Config, method: str):
        self.config, self.method = config, method
        self.last_time = None
        self.yawn_start = None
        self.yawn_counted = False
        self.yawns = deque()
        self.head_start = None

    def update(
        self,
        timestamp: float,
        *,
        valid: bool,
        mar: float | None = None,
        relative_pitch: float | None = None,
        reason: str = "",
    ) -> ExtraFeatures:
        if not math.isfinite(timestamp):
            raise ValueError("Extra-feature timestamp must be finite")
        if self.last_time is not None and timestamp <= self.last_time:
            raise ValueError("Extra-feature timestamp must be strictly increasing")
        gap = (
            self.last_time is not None and timestamp - self.last_time > self.config.max_gap_seconds
        )
        self.last_time = timestamp
        while self.yawns and self.yawns[0] < timestamp - self.config.window_seconds:
            self.yawns.popleft()
        if gap or not valid:
            self.yawn_start = self.head_start = None
            self.yawn_counted = False
        if self.method == "perclos-yawn":
            return self._update_yawn(timestamp, valid, mar, reason)
        if self.method == "perclos-head-pose":
            return self._update_head_pose(timestamp, valid, relative_pitch, reason)
        if self.method == "fusion":
            yawn_state = self._update_yawn(
                timestamp, valid and mar is not None, mar, reason
            )
            head_state = self._update_head_pose(
                timestamp,
                valid and relative_pitch is not None,
                relative_pitch,
                reason,
            )
            return replace(
                yawn_state,
                head_down_seconds=head_state.head_down_seconds,
                head_down=head_state.head_down,
                head_pose_valid=head_state.head_pose_valid,
                pose_reference_pitch=head_state.pose_reference_pitch,
                head_pose_reason=head_state.head_pose_reason,
            )
        return ExtraFeatures(yawns=len(self.yawns))

    def _update_yawn(
        self, timestamp: float, valid: bool, mar: float | None, reason: str
    ) -> ExtraFeatures:
        if not valid or mar is None or not math.isfinite(mar):
            self.yawn_start, self.yawn_counted = None, False
            return ExtraFeatures(yawns=len(self.yawns), yawn_reason=reason)
        event = False
        active_seconds = 0.0
        if mar >= self.config.yawn_threshold:
            if self.yawn_start is None:
                self.yawn_start = timestamp
            active_seconds = timestamp - self.yawn_start
            if not self.yawn_counted and active_seconds >= self.config.yawn_seconds - 1e-9:
                self.yawns.append(timestamp)
                self.yawn_counted = True
                event = True
        else:
            self.yawn_start, self.yawn_counted = None, False
        return ExtraFeatures(
            yawns=len(self.yawns),
            mar=mar,
            yawn_valid=True,
            yawn_event=event,
            yawn_active_seconds=active_seconds,
            yawn_reason="Mouth observation valid",
        )

    def _update_head_pose(
        self, timestamp: float, valid: bool, relative_pitch: float | None, reason: str
    ) -> ExtraFeatures:
        reference = self.config.head_pose_reference_degrees
        if not valid or relative_pitch is None or not math.isfinite(relative_pitch):
            self.head_start = None
            return ExtraFeatures(pose_reference_pitch=reference, head_pose_reason=reason)
        head_seconds = 0.0
        if relative_pitch >= self.config.head_down_degrees:
            if self.head_start is None:
                self.head_start = timestamp
            head_seconds = timestamp - self.head_start
        else:
            self.head_start = None
        return ExtraFeatures(
            head_down_seconds=head_seconds,
            head_down=head_seconds >= self.config.head_down_seconds - 1e-9,
            head_pose_valid=True,
            pose_reference_pitch=reference,
            head_pose_reason="Head pose valid",
        )


class ExtraTracker:
    def __init__(self, config: Config, method: str):
        self.config, self.method = config, method
        self.cues = CueTracker(config, method)
        self.baseline = config.head_pose_reference_degrees

    def update(
        self, observation: FaceObservation, timestamp: float, width: int, height: int
    ) -> ExtraFeatures:
        if self.method == "perclos-yawn":
            return self._update_yawn(observation, timestamp)
        if self.method == "perclos-head-pose":
            return self._update_head_pose(observation, timestamp, width, height)
        if self.method == "fusion":
            return self._update_fusion(observation, timestamp, width, height)
        return self.cues.update(timestamp, valid=observation.valid)

    def _extract_mar(self, observation: FaceObservation) -> tuple[float | None, str]:
        if not observation.valid or observation.landmarks is None:
            return None, observation.reason or "Mouth landmarks unavailable"
        try:
            return mouth_aspect_ratio(observation.landmarks), "Mouth observation valid"
        except (IndexError, TypeError, ValueError) as error:
            return None, str(error)

    def _extract_pose(
        self, observation: FaceObservation, width: int, height: int
    ) -> tuple[tuple[float, float, float] | None, bool, str]:
        if not observation.valid or observation.landmarks is None:
            return None, False, observation.reason or "Face landmarks unavailable"
        try:
            absolute_angles = estimate_pose(observation.landmarks, width, height)
        except (cv2.error, IndexError, TypeError, ValueError) as error:
            return None, False, str(error)
        if absolute_angles is None:
            return None, False, "Head pose unavailable"
        reference_captured = self.baseline is None
        if reference_captured:
            self.baseline = absolute_angles[0]
        pitch = (absolute_angles[0] - self.baseline + 180) % 360 - 180
        reason = (
            "Head pose valid; first valid pitch captured as reference"
            if reference_captured
            else "Head pose valid"
        )
        return (pitch, absolute_angles[1], absolute_angles[2]), True, reason

    def _update_head_pose(
        self, observation: FaceObservation, timestamp: float, width: int, height: int
    ) -> ExtraFeatures:
        angles, pose_valid, pose_reason = self._extract_pose(observation, width, height)
        if not pose_valid or angles is None:
            return replace(
                self.cues.update(timestamp, valid=False, reason=pose_reason),
                pose_reference_pitch=self.baseline,
            )
        return replace(
            self.cues.update(timestamp, valid=True, relative_pitch=angles[0]),
            angles=angles,
            pose_reference_pitch=self.baseline,
            head_pose_reason=pose_reason,
        )

    def _update_fusion(
        self, observation: FaceObservation, timestamp: float, width: int, height: int
    ) -> ExtraFeatures:
        mar, mar_reason = self._extract_mar(observation)
        angles, pose_valid, pose_reason = self._extract_pose(observation, width, height)
        pitch = angles[0] if angles is not None else None
        fallback_reason = (
            observation.reason or "Face landmarks unavailable"
            if not observation.valid
            else ""
        )
        features = self.cues.update(
            timestamp,
            valid=observation.valid,
            mar=mar,
            relative_pitch=pitch,
            reason=fallback_reason,
        )
        return replace(
            features,
            angles=angles if pose_valid else None,
            pose_reference_pitch=self.baseline,
            yawn_reason=mar_reason,
            head_pose_reason=pose_reason,
        )

    def reset_cues(self, *, reset_baseline: bool = False) -> None:
        """Clear accumulated yawn/head-down cues after recovery or manual reset."""
        self.cues.yawns.clear()
        self.cues.yawn_start = None
        self.cues.yawn_counted = False
        self.cues.head_start = None
        if reset_baseline:
            self.baseline = self.config.head_pose_reference_degrees

    def _update_yawn(self, observation: FaceObservation, timestamp: float) -> ExtraFeatures:
        mar, mar_reason = self._extract_mar(observation)
        if mar is None:
            return self.cues.update(timestamp, valid=False, reason=mar_reason)
        return self.cues.update(timestamp, valid=True, mar=mar)
