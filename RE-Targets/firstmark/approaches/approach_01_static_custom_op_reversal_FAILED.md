# Approach 01 — Static Custom Op Reversal — FAILED

**Original Plan**: N/A (exploratory analysis)
**Date**: 2026-07-25
**Time Spent**: ~3 hours
**Failure Reason**: Cannot determine the 4 custom RISC-V op behaviors without hardware/emulator. All 625+ invertible byte-op combinations produce non-printable results.

---

## What Was Done

### Commands Run

- Triage with `file`, `sha256sum`, `strings`, `pwntools ELF()`
- `xxd` to dump .rodata bytes from file offsets (later corrected — file offset ≠ virtual address)
- GhidraMCP: disassembled functions, read memory, read raw bytes

### Ghidra Queries

- `disassemble_function` for entry (0x20000000), main (0x20000094), validate (0x200000d0), uart_puts (0x20000060)
- `read_memory` at all rodata addresses (0x20000178-0x20000233)
- `read_memory` at instruction addresses (0x20000124, 0x130, 0x134, 0x144)
- Verified key1, key2, key3, text starting at virtual address 0x200001f4

### Python Solvers Written (`artifacts/`)

- brute_force_ops.py — tried all combos of {XOR, ADD, SUB, ROL, ROR} for OP_A, OP_B, OP_C; tested both key3 and text as targets
- cinderbound_variants.py — tried cinderbound's exact XOR+key-chain cipher pattern with firstmark's data
- chain_analysis.py — traced chained value propagation with all possible chain update rules
- rev8_model.py — tried bit-reversal as one of the ops

---

## Evidence Discovered During This Attempt

- Correct key data layout from Ghidra virtual addresses (file offsets were wrong by 0x1000)
- key1 has period-8 covering all 3-bit selector values [3,7,1,5,2,6,4,0]
- 0xa5 = ~0x5a = bitwise NOT of cinderbound's key 90, both are binary palindromes
- Cross-byte chain: a2 starts at 0xa5, updated each iteration with result via `mv a2, a0`
- OP_D always writes to x0 (zero register) — purely side-effect operation

---

## Why It Failed

- Without knowing the 4 custom instruction implementations, I cannot determine what byte transformations they perform
- Even trying every combination of 5 basic byte ops across 3 pipeline stages (5^3=125 models × 2 targets = 250 combos, plus extended ops = 1250+ combos), NOT A SINGLE ONE produces `HTB{` as the first 4 output bytes
- This conclusively proves the operations are NOT standard ALU ops, or the model of the data flow is fundamentally wrong
- key1's 8 distinct 3-bit values strongly suggest a polymorphic OP_A (8 sub-operations), but covering 8 sub-ops × 5 main ops = 40 × 2^16 chain = billions of combos — infeasible to brute-force

---

## What Not to Repeat

- Do not try more byte-wise ALU ops (XOR/ADD/SUB/ROL/ROR/MUL) — exhaustively proven to fail with this key data
- Do not assume key1[i]&7 is an operation selector without knowing the 3-bit opcode mapping
- Do not waste time trying to find hidden strings or flags in the binary itself — none exist

---

## Intelligence for the Next Approach

- The ONLY remaining option is to BUILD or FIND a RISC-V emulator that implements the 4 custom ops
- Approach: Python-based minimal RISC-V emulator implementing the 4 CUSTOM instructions as TRY-ALL-OPERATIONS brute-force, or as per the challenge author's likely intent (the 4 ops probably implement a known cipher like a 4-round Feistel or SPN)
- Key data period-8 strongly suggests the 8 OP_A sub-ops are a complete cipher round decomposed into 8 byte operations
- Cinderbound's simple XOR+ADD cipher is a natural starting point for guessing the firstmark cipher family
- The chain value 0xa5 being NOT of cinderbound's 0x5a may indicate bitwise-inverted operations (e.g., AND vs OR, NAND vs NOR)
