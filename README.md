# pitch-detection-yin

Pitch detection with YIN: a difference function, its cumulative mean normalisation, an absolute threshold,
and a parabola through the chosen dip for a fractional lag. YIN avoids the octave errors that plain
autocorrelation falls into, because the normalisation divides each lag's difference by its own running mean,
so a true period shows up as a dip near zero rather than as a peak that competes with lag 1.

## Layout

```
pitch/yin.py        difference_function, cumulative_mean_normalized, yin, autocorrelation_pitch
tests/test_yin.py   tones at four frequencies, a harmonic tone, silence, noise, validation
demo.py             pure and harmonic tones, a noisy tone, and a timing run
```

## Run it

```
python3 -m pytest -q
python3 demo.py
```

## Real output

```
   true Hz      pure  with harmonics  autocorrelation
       110     110.0           110.0            109.6
       220     220.0           220.1            222.2
       440     440.6           440.7            444.4
       880     885.1           885.7            888.9

220 Hz with noise: YIN 220.3 Hz, autocorrelation 222.2 Hz

50 estimates on 640 samples: 0.55 s (11.0 ms each)
```

Tests:

```
.......                                                                  [100%]
7 passed in 0.11s
```

## What the numbers say

- YIN lands on 110.0, 220.0, 440.6 and 885.1 Hz for tones at 110, 220, 440 and 880. The last one is 0.6
  percent high, which is the cost of an 80 ms window at 8 kHz with a lag grid that is not infinitely fine.
- Adding the second and third harmonics does not change the answer (110.0, 220.1, 440.7, 885.7), which is
  the case autocorrelation tends to get wrong.
- Normalised autocorrelation gets 109.6, 222.2, 444.4 and 888.9 on the same tones: close, but stuck on
  integer lags with no interpolation, so its error is larger and less even.
- With noise on a 220 Hz harmonic tone YIN returns 220.3 and autocorrelation 222.2. Both survive, YIN is
  closer.
- One estimate on 640 samples takes 11 ms in pure Python, which is the honest cost of the O(n * max_lag)
  difference function.

## Limits

- Monophonic only. Two notes at once produce one number that means neither of them.
- The difference function is O(n * max_lag) with no fast YIN transform, and `autocorrelation_pitch` is the
  same order. Real-time use needs a compiled inner loop.
- The window length is fixed by the caller; 80 ms is enough for 110 Hz and too short for 40 Hz.
- The absolute threshold is a constant, so a very quiet but clean tone can fall through to the
  minimum-seeking branch and a noisy one can pick a subharmonic.
- My first `autocorrelation_pitch` returned the sample rate itself (8000 Hz) on low tones because the raw
  correlation peaks at lag 1. The version here normalises by the energy of both windows and skips everything
  before the first negative crossing, and the README keeps the reason rather than the bug.
