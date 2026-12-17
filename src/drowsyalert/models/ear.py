import math

from drowsyalert.types import EyeObservation, EyeState, FaceObservation


def classify_ear(
    ears: tuple[float | None, float | None],
    eye_valid: tuple[bool, bool] | None,
    threshold: float,
) -> tuple[EyeState, str]:
    """Apply the bilateral EAR threshold rule to two eye values."""
    inferred_valid = tuple(value is not None and math.isfinite(value) for value in ears)
    valid = eye_valid or inferred_valid
    valid = tuple(
        flag and inferred for flag, inferred in zip(valid, inferred_valid, strict=True)
    )
    if any(flag and value >= threshold for flag, value in zip(valid, ears)):
        return EyeState.OPEN, ""
    if all(valid) and all(value < threshold for value in ears):
        return EyeState.CLOSED, ""
    return EyeState.UNKNOWN, "Bilateral EAR evidence unavailable"


class EARBackend:
    def __init__(self, threshold: float = 0.21):
        if not math.isfinite(threshold) or threshold <= 0:
            raise ValueError("EAR threshold must be finite and greater than zero")
        self.threshold = threshold

    def predict(self, observation: FaceObservation) -> EyeObservation:
        if not observation.valid:
            return EyeObservation(
                EyeState.UNKNOWN,
                source="landmark_ear",
                reason=observation.reason or "Face unavailable",
            )
        if observation.ears is None:
            return EyeObservation(
                EyeState.UNKNOWN, source="landmark_ear", reason="EAR unavailable"
            )
        state, reason = classify_ear(observation.ears, observation.eye_valid, self.threshold)
        return EyeObservation(state, source="landmark_ear", reason=reason)
