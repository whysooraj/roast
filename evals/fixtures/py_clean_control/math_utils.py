"""Small clean Python utilities for control evaluation."""


def clamp(value: float, low: float, high: float) -> float:
    """Return value clamped to the inclusive [low, high] range."""
    if low > high:
        raise ValueError(f"low ({low}) must not exceed high ({high})")
    return max(low, min(value, high))


def safe_divide(numerator: float, denominator: float) -> float | None:
    """Divide numerator by denominator, returning None when denominator is zero."""
    if denominator == 0:
        return None
    return numerator / denominator
