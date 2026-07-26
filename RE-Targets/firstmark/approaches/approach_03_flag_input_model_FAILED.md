# Approach 03 — Flag Input Symbolic & Inversion Solver — FAILED

**Original Plan**: approaches/approach_03_flag_input_model.md
**Date**: 2026-07-25
**Time Spent**: ~15 min
**Failure Reason**: Variable flag input models across 729 algebraic op permutations (with both ASCII [32..126] and byte [0..255] bounds) produced 0 printable ASCII flag candidates.

---

## What Was Done

### Commands Run

```bash
python3 artifacts/solver_04_flag_input.py
python3 artifacts/solver_05_relaxed_bounds.py
```

### Scripts Used

- `artifacts/solver_04_flag_input.py` — Z3 solver testing 729 (OP_A, OP_B, OP_C) combinations with printable ASCII bounds `[32..126]` for `flag[0..15]`. 0 solutions found.
- `artifacts/solver_05_relaxed_bounds.py` — Z3 solver testing 729 combinations with relaxed bounds `[0..255]`. 64 solutions found, but none produced printable ASCII flag strings.

---

## Evidence Discovered During This Attempt

- `main` calls `validate` at `0x200000b0` and immediately prints `ACCEPTED: The First Mark was cut in steel.` at `0x200000b8` upon return.
- `validate` does not return a boolean flag to `main`; validation enforcement happens inside `validate` (via `OP_D`).
- Testing all 729 combinations of standard 32-bit ALU operations (`XOR`, `ADD`, `SUB`, `OR`, `AND`, `ROL`, `ROR`, `MUL`) on variable inputs `flag[0..15]` with target `key3[0..15]` confirmed that no standard 3-op composition produces printable ASCII text.

---

## Why It Failed

- The assumption that `(OP_A, OP_B, OP_C)` are standard 32-bit ALU operations (`XOR`/`ADD`/`SUB`/`ROL`/`ROR`) on variable input bytes fails to generate printable ASCII strings for the `key3` targets.
- `OP_A`, `OP_B`, `OP_C`, or `OP_D` implement custom hardware logic (such as S-Box lookup tables, non-linear bit permutations, cryptographic round functions, or hardware CSR registers) that cannot be represented as standard 32-bit ALU operations.

---

## What Not to Repeat

- Do not attempt more brute-force searches over standard 32-bit ALU ops (`XOR`/`ADD`/`SUB`/`ROL`/`ROR`) with `key3` as target.

---

## Intelligence for the Next Approach

- The challenge `firstmark` relies on 4 custom hardware instructions (`CUSTOM-0` f3=0/1, `CUSTOM-1` f3=0/1).
- Without hardware documentation or a hardware trace from real RISC-V hardware implementing these custom instructions, the exact semantics of `CUSTOM-0` and `CUSTOM-1` cannot be deduced solely from the static ELF binary.
