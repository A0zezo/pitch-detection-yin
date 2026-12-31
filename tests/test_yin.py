import math
import random

import pytest

from pitch import autocorrelation_pitch, cumulative_mean_normalized, difference_function, yin


def tone(frequency, sample_rate=8000, seconds=0.08, amplitude=1.0):
    count = int(sample_rate * seconds)
    return [amplitude * math.sin(2 * math.pi * frequency * index / sample_rate) for index in range(count)]


def harmonic_tone(fundamental, sample_rate=8000, seconds=0.08):
    count = int(sample_rate * seconds)
    return [
        sum(amplitude * math.sin(2 * math.pi * harmonic * fundamental * index / sample_rate)
            for harmonic, amplitude in ((1, 1.0), (2, 0.6), (3, 0.3)))
        for index in range(count)
    ]


def test_difference_function_is_zero_at_lag_zero():
    signal = tone(200)
    differences = difference_function(signal, 40)
    assert differences[0] == 0.0
    assert all(value >= 0 for value in differences)


def test_cumulative_mean_normalisation_starts_at_one():
    normalized = cumulative_mean_normalized([0.0, 2.0, 2.0, 2.0])
    assert normalized[0] == 1.0
    assert normalized[1] == pytest.approx(1.0)


def test_pure_tones_are_detected():
    for frequency in (110, 220, 440, 880):
        estimate = yin(tone(frequency), 8000)
        assert estimate == pytest.approx(frequency, rel=0.02)


def test_harmonic_tone_gives_the_fundamental_not_an_octave():
    estimate = yin(harmonic_tone(200), 8000)
    assert estimate == pytest.approx(200, rel=0.02)


def test_silence_and_noise_give_none():
    assert yin([0.0] * 640, 8000) is None
    rng = random.Random(0)
    noise = [rng.gauss(0, 1) for _ in range(640)]
    assert yin(noise, 8000) is None


def test_autocorrelation_agrees_on_a_clean_tone():
    estimate = autocorrelation_pitch(tone(440), 8000)
    assert estimate == pytest.approx(440, rel=0.05)


def test_validation():
    with pytest.raises(ValueError):
        yin([], 8000)
    with pytest.raises(ValueError):
        yin([0.0] * 10, 0)
    with pytest.raises(ValueError):
        yin([0.0] * 10, 8000, threshold=0)
    with pytest.raises(ValueError):
        difference_function([1.0], 5)
    with pytest.raises(ValueError):
        difference_function([], 5)
    with pytest.raises(ValueError):
        cumulative_mean_normalized([])
