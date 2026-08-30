# Approach 01 — Kinetic Morse Decoding on Movement Intervals — FAILED

**Original Plan**: approaches/approach_01_audio_demod_morse.md
**Date**: 2026-08-30
**Time Spent**: 20 min
**Failure Reason**: The decoded Morse string `P4WS_1N_THE_G4RD3N` (and its variations) was rejected by the checker. The challenge "Fluffy Transform" requires a deeper transformation or alternative encoding model beyond linear Morse timing.

---

## What Was Done

- Demodulated the three carrier waves at 997 Hz (Sine), 2203 Hz (Square), and 4211 Hz (Triangle) using I/Q quadrature demodulation.
- Reconstructed 2D vector trajectory $(X(t), Y(t))$ and strobe $Z(t)$, revealing a vector drawing of a cat polygon.
- Segmented trajectory into motion and stationary states and decoded motion durations as Morse code (`P4WS_1N_THE_G4RD3N` / `P4WS_1N_TH3_G4RD3N`).
- Tested multiple casing and word variations on the platform, all of which returned "Incorrect".

---

## Evidence Discovered

1. The challenge title is **"Fluffy Transform"** (159 pts).
2. The recording contains 3 synthesizer carriers:
   - `997 Hz` (Sine)
   - `2203 Hz` (Square)
   - `4211 Hz` (Triangle)
3. The carrier envelopes trace a precise 2D cat shape across discrete waypoints $(X_k, Y_k)$ at specific timestamps $t_k$.
4. Clue: "It is not only where it goes, but when it chooses to move."
5. Potential transformations to investigate:
   - Arnold's Cat Map / Linear Affine transformation on $(X, Y, t)$
   - Coordinate grid / Polybius square / Keyboard trace mapping
   - Fourier Descriptors / Frequency domain transform of the $(X, Y)$ contour
   - Direct extraction of $(X_k, Y_k)$ and $\Delta t_k$ data points
