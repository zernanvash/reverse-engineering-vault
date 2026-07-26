# Approach 02 — b_roll Checksum Inversion

**Slug**: broll_checksum
**Status**: FAILED
**Confidence**: HIGH (correct inversion, wrong conclusion)
**Estimated Time**: 10 min
**Tier**: 2
**Tools**: Python

---

## Evidence Basis

- b_roll at 0x401370 checks a 28-byte input against expected bytes at 0x402040
- Loop uses ROL3 + XOR rolling checksum with state variables esi and ecx
- The 28-byte input that passes the check is exactly `HTB{secondhand_rough_cut_v3}`
- Narrative hints corroborate: "rough cut" → secondhand rough cut, "honest take got cut"

---

## Strategy

Invert the b_roll checksum iteration-by-iteration. For each byte `rdx`:
- Compute `esilow = esi & 0xff`, `eclow = ecx & 0xff`
- `input[rdx] = (ROR3(expected[rdx] ^ eclow) - esilow) & 0xff`
- Update `ecx += input[rdx]`, `esi += 0x1f` for next iteration

---

## Steps

1. Read expected bytes at 0x402040 (28 bytes)
2. Implement ROL3/ROR3 helper functions
3. Initialize esi=0, ecx=0x5a
4. For rdx in 0..27, compute input byte and update state
5. Verify by running the forward checksum

---

## Expected Output

28-byte input that passes b_roll: `HTB{secondhand_rough_cut_v3}` — but this is NOT the flag (user confirmed wrong). It passes the checksum but only triggers narrative text.

---

## Abort Criteria

- If the resulting string is not printable or not in HTB{...} format, re-examine register widths and carry behavior
