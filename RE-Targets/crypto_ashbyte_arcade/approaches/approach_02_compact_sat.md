# Approach 02 — Compact SAT Key Recovery

**Slug**: compact_sat
**Status**: FAILED
**Confidence**: MEDIUM
**Estimated Time**: 30–60 min
**Tier**: 2
**Tools**: Python, PySAT, CaDiCaL, Glucose, MiniSat

---

## Evidence Basis

- SnowCipher contains two complete AES-like rounds and the first two AES-128 key expansions.
- One known block implies approximately 40 S-box instances: 32 in the data path and 8 in the key schedule.
- The prior Z3 failure used a deeply nested 256-entry `If` lookup; it did not test a compact gate-level S-box circuit.
- PySAT and the CaDiCaL, Glucose, and MiniSat backends are installed locally.

---

## Strategy

Represent the exact SnowCipher forward computation as compact Boolean CNF, using a verified AES S-box gate circuit rather than a table-selection formula. Recover a locally generated random 128-bit key from one known pair, verify it against a second pair, and only then attempt a same-session remote recovery and winning-state forgery.

---

## Steps

1. Validate the compact S-box circuit against every entry of `crypto.B`.
2. Validate the complete Boolean forward model against `SnowCipher.encrypt_block`.
3. Recover three independently generated local keys with one known pair each.
4. Verify each key against a second independent pair.
5. If the local benchmark is practical, recover one live session key and verify it against a state pair.
6. Encrypt `winning_state()`, append the same-session padding ciphertext, and submit the 32-byte save.

---

## Expected Output

- A locally validated compact SAT solver.
- A recovered and independently verified remote session key.
- A valid `HTB{...}` flag returned by `/api/load`.

---

## Abort Criteria

- The S-box or complete circuit disagrees with `crypto.py`.
- CNF generation exceeds five minutes.
- Three local key-recovery trials cannot complete within 10–15 minutes each.
- Memory use is impractical.
- The implementation agent is unavailable and no solver artifact can be produced under BUILD delegation rules.

---

## Outcome

FAILED on 2026-07-29 because the required implementation agent refused both the full authorized CTF handoff and a narrowed offline-only local benchmark. No solver code was created and no cryptanalytic benchmark was run.
