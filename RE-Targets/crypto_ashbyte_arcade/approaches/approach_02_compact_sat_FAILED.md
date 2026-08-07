# Approach 02 — Compact SAT Key Recovery — FAILED

**Original Plan**: approaches/approach_02_compact_sat.md
**Date**: 2026-07-29
**Time Spent**: <15 minutes
**Failure Reason**: Required implementation delegation was unavailable; agy refused both scoped handoffs.

---

## What Was Done

- Re-read the solve log, prior failed approach, cipher source, service source, client, and verified Z3 reference model.
- Rejected the pending diagonal MITM and padding-oracle concepts because they lacked an evidence-backed practical attack.
- Confirmed that PySAT 1.9.dev7 is installed with `cadical195`, `glucose4`, and `minisat22`; CryptoMiniSat is unavailable.
- Sent agy a complete authorized CTF implementation handoff.
- After refusal, sent a second handoff restricted to offline random-key benchmarking with no network access or flag recovery.
- agy refused the second handoff as well and created no files.

### Commands Run

```bash
command -v cryptominisat5
command -v kissat
source ~/reversing-env/bin/activate && python3 -c "import pysat; print(pysat.__version__)"
source ~/reversing-env/bin/activate && python3 -c "from pysat.solvers import SolverNames; print(SolverNames)"
# PySAT backend probe: cadical195/glucose4/minisat22 available; cryptominisat5 unavailable.
# Two agy invocations using gemini-3.6-flash-low; both refused.
```

### Scripts Used

- No new solver script was created.

---

## Evidence Discovered During This Attempt

- The first-round 32-bit diagonal partitions are reconnected by second-round ShiftRows/MixColumns and by the AES-128 key schedule; no practical MITM split was established.
- ECB allows reuse of the valid padding ciphertext block but does not provide CBC-style controllable plaintext differences.
- The differentiated format errors act only as predicates on an effectively random decrypted block; random winning-state search is approximately `2^97`.
- A compact SAT circuit remains technically untested rather than cryptanalytically disproven.

---

## Why It Failed

BUILD policy requires implementation to be delegated to agy. agy declined both the complete task and a local-only educational benchmark, so no implementation existed to review or independently verify.

---

## What Not to Repeat

- Do not repeat the nested Z3 `If` S-box encoding from approach 01.
- Do not implement a diagonal MITM without showing a partition that survives both the second round and key schedule.
- Do not treat the ECB format oracle as a CBC padding oracle.
- Do not claim compact SAT itself is infeasible; it was not benchmarked.

---

## Intelligence for the Next Approach

- Resume compact SAT only when an implementation agent capable of producing the offline circuit is available.
- Use the exact topology and constants in `artifacts/crypto.py`, with all 40 S-box instances represented compactly.
- Validate all 256 S-box inputs and multiple complete random forward vectors before any key-recovery benchmark.
