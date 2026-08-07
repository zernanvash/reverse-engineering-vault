# Approach 01 — Z3 Key Recovery from Known (P,C) Pairs

**Slug**: z3_key_recovery
**Status**: FAILED
**Confidence**: HIGH
**Estimated Time**: 30 min
**Tier**: 2
**Tools**: Python, Z3, requests, pwntools

---

## Evidence Basis

- SnowCipher is a 2-round AES-like SPN with AES S-box, ShiftRows, MixColumns, standard AES-128 key schedule.
- `/api/death` provides up to 16 known (P,C) pairs per session + 1 known padding block (0x10×16).
- `/api/load` error oracle reveals which field fails in decrypted plaintext.
- 2-round AES is overdetermined with 17 known (P,C) pairs: 272 byte equations on 16 key bytes.
- The AES S-box is nonlinear, so the key-recovery constraints require nonlinear Boolean reasoning.

---

## Strategy

Use Z3 SMT solver with 128 boolean variables (or 16 byte variables) for the master key. Encode the full 2-round encryption for each (P,C) pair as constraints. The S-box is encoded via a Python function that generates If-then-else expressions (one per S-box entry). With 17 known pairs, the system is vastly overdetermined and should converge quickly.

---

## Steps

1. Write a client script to connect to the remote, create a session, generate 16 different valid states, send each to `/api/death`, and record (P,C) pairs + padding block.
2. Write the Z3 solver with:
   - 16 byte-valued BitVec variables for the master key
   - Key schedule expansion (rk0, rk1, rk2) as Z3 expressions
   - S-box as lookup with z3.If cascades
   - Encryption constraints for each (P,C) pair
   - Bit-vector arithmetic for MixColumns and AddRoundKey
3. Run solver, extract key, verify against all (P,C) pairs.
4. Encrypt the winning state using the recovered key.
5. Submit to `/api/load`, capture flag.

---

## Expected Output

- Recovered 128-bit master key (16 bytes).
- Winning state ciphertext that returns "ok" + flag from `/api/load`.
- Flag printed to stdout.

---

## Abort Criteria

- Remote server unreachable.
- Z3 solver does not converge within 5 minutes.
- Z3 solver produces incorrect key (fails to encrypt padding block correctly).

---

## Outcome

FAILED on 2026-07-29. The evidence-correct forward model was verified against the concrete implementation, but solving exceeded the five-minute abort criterion. See `approach_01_z3_key_recovery_FAILED.md`.
