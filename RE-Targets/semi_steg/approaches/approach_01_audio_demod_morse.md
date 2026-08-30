# Approach 01 — Harmonic Demodulation & Kinetic Morse Decoding

**Slug**: `audio_demod_morse`
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, scipy.signal, numpy, Pillow

---

## Evidence Basis

- Harmonic spectrum analysis showed three pure synthesizer components:
  - Fundamental at `997 Hz` with no harmonics (pure Sine).
  - Fundamental at `2203 Hz` with odd harmonics at $1/n$ amplitude (Square wave).
  - Fundamental at `4211 Hz` with odd harmonics at $1/n^2$ amplitude (Triangle wave).
- Demodulating the three carrier envelopes yielded continuous coordinates $(X(t), Y(t))$ and state $Z(t)$.
- The $XY$ trajectory traces the vertices of a 2D cat shape.
- The movement and dwell intervals between polygon vertices follow standard Morse code timing.

---

## Strategy

1. Demodulate the three carriers using I/Q quadrature mixing and Butterworth low-pass filtering.
2. Track the envelope signals $A_1(t)$ (X), $A_2(t)$ (Y), and $A_3(t)$ (Z/Pen).
3. Compute the velocity $\sqrt{\dot{X}^2 + \dot{Y}^2}$ to detect stationary periods and movement phases.
4. Classify move durations into Morse dots (`~0.085s`) and dashes (`~0.235s`), and stationary durations into intra-element gaps (`~0.065s`), character breaks (`~0.215s`), and word spaces (`~0.470s`).
5. Decode each word and concatenate.

---

## Steps

1. Extract carrier envelopes with `scipy.signal`.
2. Segment trajectory into motion and stationary states.
3. Decode Morse stream into ASCII characters.
4. Output final flag in `kaspersky{...}` format.

---

## Expected Output

`kaspersky{P4WS_1N_THE_G4RD3N}`
