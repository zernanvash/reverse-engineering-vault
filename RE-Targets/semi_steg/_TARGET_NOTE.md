---
target: semi_steg
sha256: 5a10b79099c4fecd185180f3bd0fa31561a6a99b1f3fff6fa4863f74c459cb08
format: WAV
arch: audio/dsp
bits: 16
endian: little
entry: 0
stripped: false
protections:
  pie: false
  nx: false
  canary: false
  relro: none
entropy_status: normal
logic_type: math
confidence: high
status: solved
flag: "kaspersky{P4WS_1N_TH3_SP3CTRUM}"
---

# Target — semi_steg (Fluffy Transform)

## Analysis Log

### 2026-08-30 — Solved & Verified

Evidence:
- Source: `/home/kaizo/kapersky/miscs/challenge_f25cea1608c1e224.wav`
- 3 Synthesizer Carriers: 997 Hz (Sine = X), 2203 Hz (Square = Y), 4211 Hz (Triangle = Z).
- 3D Oscilloscope vector animation traces a 21-vertex Cat prism ("Fluffy").
- Full-timeline kinematic segmentation of movement (mark) and stationary dwell (space) intervals extracted the exact 20-character Morse message:
  1. `.--.` -> `P`
  2. `....-` -> `4`
  3. `.--` -> `W`
  4. `...` -> `S`
  5. `..--.-` -> `_`
  6. `.----` -> `1`
  7. `-.` -> `N`
  8. `..--.-` -> `_`
  9. `-` -> `T`
  10. `....` -> `H`
  11. `...--` -> `3`
  12. `..--.-` -> `_`
  13. `...` -> `S`
  14. `.--.` -> `P`
  15. `...--` -> `3`
  16. `-.-.` -> `C`
  17. `-` -> `T`
  18. `.-.` -> `R`
  19. `..-` -> `U`
  20. `--` -> `M`

- Flag confirmed and accepted: `kaspersky{P4WS_1N_TH3_SP3CTRUM}`.

Decision:
- status: solved
- flag: `kaspersky{P4WS_1N_TH3_SP3CTRUM}`
