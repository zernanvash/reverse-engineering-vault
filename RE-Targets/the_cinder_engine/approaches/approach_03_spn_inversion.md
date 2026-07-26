# Approach 03 — Direct 8-Layer SPN Inversion

**Slug**: spn_inversion
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, GF(2) matrix inversion

---

## Evidence Basis

- Disassembly confirms SPN structure: `input XOR K0`, then 8 rounds of `SBOX(state)` → `M(state)` → `state XOR Kk`, then compare against ROM target at 0x12e4.
- S-box at ROM 0x10c4 is bijective (256 unique values).
- 32×32 linear mixing matrix M is extractable from XOR-trace at PC 0x0070–0x1070 and is invertible over GF(2).
- 9 round keys at ROM 0x11c4 (0..8): K0 (initial XOR), K1..K8 (post-mixing XOR per round).
- Counter r6 starts at 1, increments each round, exits when r6 == 9 → exactly 8 rounds.
- Success: outputs `input[i] XOR XOR_ROM[0x1304 + i]` for 26 bytes.
- Existing `solve_cinder_fast_gf2.py` failed due to nine-round topology error (reversed 9 rounds of `M(S(state XOR Kr))` instead of 8 rounds of `S(state) → M(state) → XOR Kk`).
- Correct reversal implemented in `artifacts/solve_cinder_correct_spn.py`.

---

## Strategy

1. Extract 32×32 GF(2) matrix M and invert it.
2. Build inverse S-box from the bijective S-box table.
3. Reverse exactly 8 SPN layers from target: `state XOR Kk → inv_M → inv_SBOX`.
4. After 8 reversals, XOR with K0 to recover the required 32-byte VM input.
5. Forward-verify: run the same SPN forward on recovered input and compare with target.
6. Compute 26-byte flag by XORing first 26 recovered input bytes with XOR_ROM at 0x1304.
7. Save solver as `artifacts/solve_cinder_correct_spn.py`.

---

## Execution & Result

- The solver `artifacts/solve_cinder_correct_spn.py` successfully inverted the 32x32 GF(2) matrix M.
- It reversed all 8 rounds from `target` at `0x12e4` down to round 1, then XORed with `K0` to recover input: `83efaaac9b9a46fbfe0cb665e082127080782320d51c1d134f5bcd157abaf50f`.
- Forward-verification passed byte-for-byte against target state.
- Flag calculated: `HTB{c1nd3r_3ng1n3_unw0und}`.

