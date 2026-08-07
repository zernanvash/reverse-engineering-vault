# Approach 01 — Z3 Key Recovery from Known (P,C) Pairs — FAILED

**Original Plan**: approaches/approach_01_z3_key_recovery.md
**Date**: 2026-07-29
**Time Spent**: >30 minutes
**Failure Reason**: The evidence-correct Z3 model did not converge within the five-minute abort limit.

---

## What Was Done

- Implemented `artifacts/snowcipher_z3.py` with the observed two-round SnowCipher topology and AES-128 key schedule.
- Corrected logical rotation and RCON byte placement errors, then checked concrete symbolic encryption against `artifacts/crypto.py`.
- Implemented `artifacts/client.py` for session creation, death-save collection, and load requests.
- Tried direct Z3 solving and several tactic/S-box representations.
- Tried bit-blasting and CNF conversion; bit-blasting completed, but Tseitin conversion/export and solving did not produce a key within the allotted time.

### Commands Run

```bash
source ~/reversing-env/bin/activate
# Repeated Python harnesses compared encrypt_block_z3 with SnowCipher.encrypt_block.
# Direct Z3 solving was terminated after exceeding five minutes.
# Z3 simplify + bit-blast completed in approximately one second on one pair.
# tseitin-cnf/custom DIMACS conversion exceeded five minutes on the full formula.
```

### Scripts Used

- `artifacts/snowcipher_z3.py` — symbolic two-round cipher and key schedule.
- `artifacts/client.py` — remote API and known-pair collection helpers.

---

## Evidence Discovered During This Attempt

- The symbolic forward model can match the concrete Python cipher after fixing RotWord to use logical right shift and applying RCON to the most-significant word byte.
- A direct 256-way `If` S-box encoding expands into a deeply nested Boolean formula; one known pair did not solve within five minutes.
- The AES-128 schedule is reversible from round key 2, but that observation alone leaves a 128-bit search and does not establish the planned efficient meet-in-the-middle split.
- A 256-text square/integral structure cannot be collected under the observed limit of 16 death saves per session key.

---

## Why It Failed

The plan assumed that overdetermination from known pairs would make the SMT instance converge quickly. In practice, additional pairs do not remove the nonlinear SAT difficulty, and the table-based S-box encoding exceeded the approach's five-minute abort criterion even with one pair.

---

## What Not to Repeat

- Do not rerun the same Z3 `If`-cascade S-box model with more known pairs; one pair already exceeded the time limit.
- Do not claim that reversibility of round key 2 provides a practical MITM without an evidence-backed independent key partition.
- Do not use the placeholder `artifacts/flag.txt` as a recovered remote flag.

---

## Intelligence for the Next Approach

- Preserve `artifacts/snowcipher_z3.py` as a forward-model reference, not as a viable solver.
- A later approach needs either a compact, independently verified SAT/CNF S-box circuit or a rigorously derived cryptanalytic split.
- The remote session key changes between sessions, and only 16 chosen state blocks are available under one key.
