"""Pitch detection with the YIN algorithm: a difference function, its cumulative mean normalisation, and
an absolute threshold.

YIN avoids the octave errors that plague plain autocorrelation by measuring the squared difference between
the signal and itself shifted by a lag, then normalising that difference by its own running mean. A true
period shows up as a dip below a small threshold; the first dip that passes is the answer, and a parabola
through its three points gives a fractional lag so the estimate is not stuck on whole samples.
"""
from __future__ import annotations


def difference_function(signal, max_lag: int):
    values = [float(value) for value in signal]
    if not values:
        raise ValueError("signal is empty")
    if max_lag < 1:
        raise ValueError("max_lag must be at least 1")
    if max_lag >= len(values):
        raise ValueError("max_lag must be smaller than the signal length")
    differences = []
    for lag in range(max_lag + 1):
        total = 0.0
        for index in range(len(values) - lag):
            delta = values[index] - values[index + lag]
            total += delta * delta
        differences.append(total)
    return differences


def cumulative_mean_normalized(differences):
    values = [float(value) for value in differences]
    if not values:
        raise ValueError("no differences")
    normalized = [1.0]
    running = 0.0
    for lag in range(1, len(values)):
        running += values[lag]
        normalized.append(values[lag] * lag / running if running else 1.0)
    return normalized


def yin(signal, sample_rate: float, max_lag=None, threshold: float = 0.15):
    """The fundamental frequency in Hz, or None when no dip is convincing."""
    values = [float(value) for value in signal]
    if not values:
        raise ValueError("signal is empty")
    if sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    if not 0 < threshold < 1:
        raise ValueError("threshold must be in (0, 1)")
    if max_lag is None:
        max_lag = len(values) // 2
    differences = difference_function(values, max_lag)
    normalized = cumulative_mean_normalized(differences)
    best = None
    for lag in range(2, len(normalized)):
        if normalized[lag] < threshold:
            while lag + 1 < len(normalized) and normalized[lag + 1] < normalized[lag]:
                lag += 1
            best = lag
            break
    if best is None:
        lowest = min(range(2, len(normalized)), key=lambda lag: normalized[lag])
        if normalized[lowest] > 0.5:
            return None
        best = lowest
    if 1 <= best < len(normalized) - 1:
        left, middle, right = normalized[best - 1], normalized[best], normalized[best + 1]
        denominator = left - 2 * middle + right
        offset = 0.5 * (left - right) / denominator if denominator else 0.0
        return sample_rate / (best + offset)
    return sample_rate / best


def autocorrelation_pitch(signal, sample_rate: float, max_lag=None):
    """Normalised autocorrelation, for comparison: the first peak after the correlation goes negative.

    The raw version of this is what gives autocorrelation its octave reputation: the highest raw sum is
    often at lag 1, which is not a period at all. Dividing by the energy of both overlapping windows and
    skipping everything before the first negative crossing is the standard fix.
    """
    values = [float(value) for value in signal]
    if not values:
        raise ValueError("signal is empty")
    if max_lag is None:
        max_lag = len(values) // 2
    energy = sum(value * value for value in values)
    if energy == 0:
        return None
    scores = []
    for lag in range(1, max_lag):
        overlap = len(values) - lag
        total = sum(values[index] * values[index + lag] for index in range(overlap))
        tail = sum(values[index + lag] ** 2 for index in range(overlap))
        denominator = (energy * tail) ** 0.5
        scores.append(total / denominator if denominator else 0.0)
    crossed = False
    for index, score in enumerate(scores):
        if score < 0:
            crossed = True
            continue
        if crossed and score > 0 and (index + 1 == len(scores) or scores[index + 1] <= score):
            return sample_rate / (index + 1)
    return None
