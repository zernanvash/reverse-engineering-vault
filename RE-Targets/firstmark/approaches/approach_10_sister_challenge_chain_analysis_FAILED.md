# Approach 10 — Sister Challenge Chain Analysis & Hardware Traps — FAILED

**Original Plan**: approaches/approach_10_sister_challenge_chain_analysis.md
**Date**: 2026-08-14
**Time Spent**: 20 min
**Failure Reason**: Custom RISC-V opcode semantics (`OP_A`, `OP_B`) require hardware-level emulation or author spec; static chain transformations do not produce printable flags.

---

## What Was Done

1. Disassembled full `.text` section of `first-mark.elf` byte-by-byte using custom 32-bit RISC-V decoder.
2. Extracted `.rodata` keys (`KEY1`, `KEY2`, `KEY3`) and embedded phrase `" keep your steel"`.
3. Modeled `cinderbound` sister challenge key-mixing algorithm (`key = 90` / `0x5a` vs `firstmark` initial state `0xa5`).
4. Executed `artifacts/solver_10_sister_chain.py` testing candidate transformations.

---

## Evidence Discovered During This Attempt

- `first-mark.elf` memory layout: `.text` at `0x20000000`, `.rodata` at `0x20000178`, `.bss` at `0x80000000`.
- `.rodata` strings: `"the stone witnesses. it does not bargain. read the four marks or be cast out."` and `"ACCEPTED: The First Mark was cut in steel."`.
- `.rodata` key buffers at `0x200001f4` (KEY1), `0x20000204` (KEY2), `0x20000214` (KEY3), `0x20000224` (`" keep your steel"`).

---

## Why It Failed

The custom RISC-V instructions (`OP_A` and `OP_B`) use non-standard `CUSTOM-0` (`0x0b`) opcodes whose execution logic is defined in hardware (or custom processor core) and cannot be uniquely inferred from static analysis alone.

---

## What Not to Repeat

- Do not assume `OP_A` or `OP_B` can be solved via standard ALU operations without hardware traces.
- Do not submit `HTB{keep_your_steel}` or `HTB{b47e39fd5eec930f0206524522d4f4e7}` (both rejected by live checker).
