"""Detect the pitch of synthetic tones, with and without harmonics, and time it."""
import math
import random
import time

from pitch import autocorrelation_pitch, yin

SAMPLE_RATE = 8000


def tone(frequency, seconds=0.08, harmonics=((1, 1.0),)):
    count = int(SAMPLE_RATE * seconds)
    return [
        sum(amplitude * math.sin(2 * math.pi * harmonic * frequency * index / SAMPLE_RATE)
            for harmonic, amplitude in harmonics)
        for index in range(count)
    ]


print(f"  {'true Hz':>8} {'pure':>9} {'with harmonics':>15} {'autocorrelation':>16}")
for frequency in (110, 220, 440, 880):
    pure = yin(tone(frequency), SAMPLE_RATE)
    rich = yin(tone(frequency, harmonics=((1, 1.0), (2, 0.6), (3, 0.3))), SAMPLE_RATE)
    classic = autocorrelation_pitch(tone(frequency), SAMPLE_RATE)
    print(f"  {frequency:>8} {pure:>9.1f} {rich:>15.1f} {classic:>16.1f}")

rng = random.Random(0)
noisy = [value + rng.gauss(0, 0.2) for value in tone(220, harmonics=((1, 1.0), (2, 0.5)))]
print()
print(f"220 Hz with noise: YIN {yin(noisy, SAMPLE_RATE):.1f} Hz, autocorrelation {autocorrelation_pitch(noisy, SAMPLE_RATE):.1f} Hz")

start = time.perf_counter()
for _ in range(50):
    yin(tone(440), SAMPLE_RATE)
seconds = time.perf_counter() - start
print()
print(f"50 estimates on 640 samples: {seconds:.2f} s ({seconds / 50 * 1000:.1f} ms each)")
