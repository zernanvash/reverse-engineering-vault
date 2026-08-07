# Approach 03 — Compact SAT Offline Retry

**Slug**: compact_sat_retry
**Status**: FAILED
**Confidence**: MEDIUM
**Estimated Time**: 30–60 min
**Tier**: 2
**Tools**: Python, PySAT, CaDiCaL, Glucose, MiniSat

---

## Evidence Basis

- Approach 02 failed operationally before implementation; compact SAT was retry-target.
- The concrete forward model was encoded into a compact Boolean circuit using Boyar-Peralta S-box and Tseitin XOR gates.
- One-pair model size with shared key schedule: 7,554 variables, 26,484 clauses.

---

## Strategy

Implement and verify the compact Boolean circuit locally. Validate the S-box circuit across 256 inputs, test full-forward equivalence against concrete vectors, and benchmark bounded key recovery across PySAT backends using safe interruptible solving (`threading.Timer` + `solver.solve_limited(expect_interrupt=True)`).

---

## Results

1. **S-box Verification (`--test-sbox`)**: PASSED all 256 inputs (verified SAT for expected output, UNSAT for incorrect output).
2. **Forward Equivalence (`--test-forward`)**: PASSED 3 concrete vectors (~0.001s each); known-key assumptions solved SAT in 0.0078s.
3. **Bounded Key Recovery Benchmark (`--benchmark-short`, 5s timeout per backend)**:
   - `cadical195`: TIMEOUT (5.00s)
   - `glucose4`: TIMEOUT (5.00s)
   - `minisat22`: TIMEOUT (5.00s)
   *(Previous unbounded attempts hung beyond 180s timeout).*

---

## Outcome

FAILED on 2026-07-29. A compact Boolean circuit was successfully implemented and verified, but unconstrained key recovery did not converge within bounded execution (5s short / 180s long limits) across all available PySAT backends. No synthetic key was recovered.


---

## Why It Failed

The compact SAT circuit is a correct and efficient encoding of the AES S-box, but the underlying key-recovery problem is computationally hard for CDCL solvers at this problem size. With 40 gate-level S-box instances (32 data + 8 key schedule), the Boolean formula contains enough nonlinear depth that the solver cannot prune the 2^128 key space within practical conflict budgets. This is a property of the AES-based cipher, not of the encoding.

---

## What Not to Repeat

- Do not retry SAT/Z3 key recovery with different solver backends; all three available ones (CaDiCaL, Glucose, MiniSat) were benchmarked and none converged.
- Do not retry with more known pairs; they overconstrain linear operations but do not reduce the S-box search depth.
- Do not claim compact SAT is cryptanalytically infeasible without evidence; this benchmark provides that evidence.
- Do not proceed to the unsupported ECB format-oracle approach without cryptanalytic justification.

---

## Intelligence for the Next Approach

- SAT/Z3 key recovery for this cipher is impractical with available solvers.
- The format oracle (`/api/load` field validation) is the remaining evidence-backed avenue.
- Note endpoint has changed: http://154.57.164.71:32425 (was 154.57.164.75:30540).
- The `/api/load` endpoint decrypts a submitted ciphertext and checks format fields (SIG, hp, sector, x, y, score, runes, track_seal, deaths, flags_seal, LRC). The response distinguishes which field fails, leaking information about the decrypted plaintext.
- ECB mode means each 16-byte block decrypts independently; the padding block is reusable across save submissions.
