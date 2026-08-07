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

