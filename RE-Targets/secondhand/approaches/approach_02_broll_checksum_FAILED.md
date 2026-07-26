# Approach 02 — b_roll Checksum Inversion — FAILED

**Original Plan**: approaches/approach_02_broll_checksum.md
**Date**: 2026-07-26
**Time Spent**: 10 min
**Failure Reason**: Inversion correctly produces `HTB{secondhand_rough_cut_v3}` but user confirmed it is NOT the flag. b_roll is a narrative decoy.

---

## What Was Done

### Commands Run

- Read expected bytes at 0x402040 from binary (28 bytes)
- Implemented ROL3/ROR3 + XOR rolling checksum inversion
- Produced 28-byte input `HTB{secondhand_rough_cut_v3}`
- Forward model verified: checksum passes
- Patched binary run: narrative text prints, no flag

### Scripts Used

- `artifacts/solver_broll.py` — inverted checksum

---

## Evidence Discovered During This Attempt

- Expected bytes at 0x402040: `18 39 f2 fe cc 26 63 ac 6e 10 db 22 ef d9 42 33 61 2e d3 4b 10 da e8 6c c3 b3 04 17`
- Initial ecx=0x5a, esi=0, increment=0x1f
- Checksum formula: `ROL3((input[rdx] + esi) & 0xff) ^ (ecx & 0xff) == expected[rdx]`

---

## Why It Failed

The b_roll function is a narrative path, not the flag validation path. Passing it only prints story text ("trailer ending" narrative). The flag must be the 16-byte input to `threat_level_midnight`.

---

## What Not to Repeat

- Do not treat any narrative-printing function as producing the flag
- The flag is the CORRECT INPUT to a function, not something the binary prints

---

## Intelligence for the Next Approach

- `threat_level_midnight` at 0x4014f0 is the real 16-byte validator
- S-box: S(x) = (x * 27) % 256 ^ 0x63
- PRNG seed: 0x9e3779b97f4a7c15 generates 176 bytes
- Final XOR constant: 7ac4119e386df0528b2fd74019a663ec
