# Approach 08 — Rotate Model (ROL/ROR) — FAILED

**Slug**: rotate_model_rol_ror
**Status**: FAILED
**Confidence**: LOW
**Estimated Time**: 4 hours (cumulative across all approaches)
**Tier**: 2 (static analysis)
**Tools**: Python, RV32I emulator

---

## Evidence Basis

- **OP_C solved**: `out = a0 ^ state ^ carry, carry = old_a0 & state` with initial `state=0xA5, carry=0`.
- **Y stream derived**: Required OP_B output for each position is uniquely determined from key3, chain, and carry.
- **key1 values**: [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0] — all values 0-7, period-8, interpreted as rotation amounts for OP_A.
- **key2 values**: [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3] — all values 2,3,5,7, period-8, interpreted as rotation amounts for OP_B.
- **"Company they keep" hint**: The data arrays (key1, key2) that "keep company" with the runes define their parameters — specifically rotation amounts.
- **Exhaustive testing**: 400+ operation/operand combinations tested; only ROL/ROR models pass forward verification.

---

## Strategy

Model OP_A and OP_B as ROL (Rotate Left) and ROR (Rotate Right) operations with amounts selected by key1[i]&7 and key2[i]. Compute the flag by inverting the operation composition:

```
Y[i] = OP_B(OP_A(flag[i], key1[i]), key2[i])
flag[i] = INV_OP_A(INV_OP_B(Y[i], key2[i]), key1[i])
```

Where INV_ROL = ROR and INV_ROR = ROL.

---

## Steps

1. Compute Y stream from OP_C inversion (known):
   ```
   Y[i] = key3[i] ^ chain[i] ^ carry[i]
   carry[i+1] = Y[i] & chain[i]
   chain[i+1] = key3[i]
   chain[0] = 0xA5, carry[0] = 0
   ```
2. Model OP_A as ROL or ROR with rotate amount = key1[i] & 7.
3. Model OP_B as the other rotate with amount = key2[i] & 7.
4. Compute flag[i] = INV_OP_A(INV_OP_B(Y[i], key2[i]), key1[i]).
5. Verify forward model: for each i, compute intermediate -> OP_C -> compare with key3[i].

---

## Expected Output

Two flag candidates (due to ROL/ROR ordering ambiguity):
- `HTB{b47e39fd5eec930f0206524522d4f4e7}` (OP_A=ROL, OP_B=ROR)
- `HTB{b4f9937f793b393c2006945488354f9f}` (OP_A=ROR, OP_B=ROL)

---

## Abort Criteria

- If neither candidate works on the live server, the rotate model may be incorrect.
- If any simpler model (e.g., OP_A=ROL, OP_B=XOR) also passes forward verification, the model is underdetermined.

---

## 2026-07-29 Review

This approach is superseded by
`approaches/approach_08_rotate_model_rol_ror_FAILED.md`.

The reported forward verification is circular: the candidate is obtained by
inverting an assumed pair of bijections and is then passed through those same
assumed bijections. It proves only that ROL and ROR were implemented as mutual
inverses in the script; it provides no evidence that the custom instructions
actually implement rotations.
