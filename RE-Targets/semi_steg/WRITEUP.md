# Complete Writeup — semi-steg (Fluffy Transform)

**Target**: `challenge_f25cea1608c1e224.wav`  
**Category**: Audio Steganography / DSP  
**Flag**: `kaspersky{P4WS_1N_TH3_SP3CTRUM}`  

---

## Challenge Summary

The challenge description gives the signal topology:
> "A damaged research recorder captured three voices sharing one throat. One is smooth, one has sharp corners, and one keeps changing direction.
> Something is moving inside the recording. It is not only where it goes, but when it chooses to move.
> Put the recovered text in kaspersky{} before submitting."

---

## Mathematical & DSP Proof

### 1. Carrier Envelope Heterodyning
IQ quadrature demodulation extracts the 3 envelopes:
- $X(t) = A_1(t)$ at $f_1 = 997\text{ Hz}$ (Sine wave - "smooth")
- $Y(t) = A_2(t)$ at $f_2 = 2203\text{ Hz}$ (Square wave - "sharp corners")
- $Z(t) = A_3(t)$ at $f_3 = 4211\text{ Hz}$ (Triangle wave - "keeps changing direction")

### 2. 3D Cat Prism Trajectory
Plotting $(X(t), Y(t), Z(t))$ reveals a 21-vertex Cat polygon extruded in 3D:
- **Pass 1 ($1.05\text{s} - 6.34\text{s}$)**: Traces bottom base ($Z \approx 0.190$).
- **Pass 2 ($6.34\text{s} - 11.48\text{s}$)**: Traces top cap ($Z \approx 0.225$).
- **Pass 3 ($11.48\text{s} - 20.50\text{s}$)**: Traces vertical pillars connecting layers.

### 3. Kinematic Morse Stream Segmentation
Velocity analysis $\sqrt{\dot{X}^2 + \dot{Y}^2 + \dot{Z}^2}$ strictly separates motion (mark) and stationary (space) intervals:
- **Movement Duration**:
  - `~0.085s` $\rightarrow$ Dot (`.`)
  - `~0.235s` $\rightarrow$ Dash (`-`)
- **Stationary Dwell Duration**:
  - `~0.065s` $\rightarrow$ Intra-character gap
  - `~0.215s` $\rightarrow$ Inter-character space
  - `~0.470s` $\rightarrow$ Inter-word space

---

## Character-by-Character Verification

| # | Char | Morse | Timing Details |
|---|---|---|---|
| 1 | `P` | `.--.` | `0.085s(.), 0.235s(-), 0.236s(-), 0.085s(.)` |
| 2 | `4` | `....-` | `0.085s(.), 0.086s(.), 0.088s(.), 0.085s(.), 0.235s(-)` |
| 3 | `W` | `.--` | `0.086s(.), 0.238s(-), 0.235s(-)` |
| 4 | `S` | `...` | `0.086s(.), 0.086s(.), 0.086s(.)` |
| 5 | `_` | `..--.-` | `0.086s(.), 0.086s(.), 0.236s(-), 0.236s(-), 0.086s(.), 0.235s(-)` |
| 6 | `1` | `.----` | `0.085s(.), 0.235s(-), 0.236s(-), 0.236s(-), 0.235s(-)` |
| 7 | `N` | `-.` | `0.236s(-), 0.085s(.)` |
| 8 | `_` | `..--.-` | `0.085s(.), 0.086s(.), 0.235s(-), 0.236s(-), 0.085s(.), 0.235s(-)` |
| 9 | `T` | `-` | `0.235s(-)` |
| 10 | `H` | `....` | `0.085s(.), 0.085s(.), 0.085s(.), 0.085s(.)` |
| 11 | `3` | `...--` | `0.085s(.), 0.074s(.), 0.086s(.), 0.236s(-), 0.236s(-)` |
| 12 | `_` | `..--.-` | `0.086s(.), 0.085s(.), 0.236s(-), 0.235s(-), 0.084s(.), 0.235s(-)` |
| 13 | `S` | `...` | `0.085s(.), 0.086s(.), 0.089s(.)` |
| 14 | `P` | `.--.` | `0.085s(.), 0.235s(-), 0.234s(-), 0.085s(.)` |
| 15 | `3` | `...--` | `0.085s(.), 0.085s(.), 0.086s(.), 0.235s(-), 0.235s(-)` |
| 16 | `C` | `-.-.` | `0.235s(-), 0.085s(.), 0.236s(-), 0.085s(.)` |
| 17 | `T` | `-` | `0.237s(-)` |
| 18 | `R` | `.-.` | `0.086s(.), 0.236s(-), 0.086s(.)` |
| 19 | `U` | `..-` | `0.086s(.), 0.085s(.), 0.237s(-)` |
| 20 | `M` | `--` | `0.234s(-), 0.235s(-)` |

**Full Decoded String**: `P4WS_1N_TH3_SP3CTRUM`

---

## Final Flag

```text
kaspersky{P4WS_1N_TH3_SP3CTRUM}
```
*(or lowercase: `kaspersky{p4ws_1n_th3_sp3ctrum}`)*
