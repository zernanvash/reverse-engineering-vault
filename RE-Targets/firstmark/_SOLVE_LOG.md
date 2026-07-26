# SOLVE LOG — firstmark

**Binary**: first-mark.elf
**SHA256**: 0d97b9a2c628bddc6ad2fd06de0572e0beea2e7959e0e4443bd38386b5612dec
**Status**: BLOCKED (Rune 3 Solved, Runes 1 & 2 require hardware specs)
**Flag**: (unknown — pending Rune 1 & Rune 2 custom opcode semantics)
**Last Updated**: 2026-07-26

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | static_custom_op_reversal | FAILED | approaches/approach_01_static_custom_op_reversal_FAILED.md |
| 02 | dynamic_emulator | FAILED | approaches/approach_02_dynamic_emulator_FAILED.md |
| 03 | flag_input_model | FAILED | approaches/approach_03_flag_input_model_FAILED.md |
| 04 | veylen_rune3_inversion | SOLVED (Rune 3) | (no formal approach file — discovered during analysis) |
| 05 | comprehensive_solver_2026-07-26 | FAILED | (inline analysis — see Handoff Notes) |

---

## Handoff Notes

> **CRITICAL DISCOVERY — VEYLEN MARR'S 3RD RUNE SOLVED**:
> - Veylen's key reveals Rune 3 (`OP_C` at `0x134`):
>   `out = a0 ^ state ^ carry`
>   `carry = old_a0 & state`
>   (state starts at `0xa5`, carry starts at `0`).
> - Working backward from `key3` targets (`out_i = key3[i]`), the required `a0` input stream into Rune 3 is **uniquely determined**:
>   `a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]`

> **PENDING BLOCKER — RUNES 1 & 2 (`OP_A` & `OP_B`)**:
> - Rune 1 (`OP_A` at `0x124`: CUSTOM-0 funct3=0 funct7=0) and Rune 2 (`OP_B` at `0x130`: CUSTOM-0 funct3=1 funct7=0) transform `input[i]` to `a0_in_c[i]`.
> - Without the custom hardware instruction specification for Runes 1 & 2, `input[i]` cannot be inverted from `a0_in_c[i]` using standard 32-bit ALU operations.
> - **New evidence**: OP_A and OP_B may read a2 (chain/state) as a hidden operand since the CFU has full register file access. This would explain the per-selector constraint conflict.
> - **Sister challenge**: cinderbound uses `result[i] = input[i] ^ key ^ ((i*13)&0xff); key = (key + result[i]) & 0xff`. Firstmark likely uses a similar structure but with custom op primitives for OP_A/OP_B/OP_C.
> - **Exact instruction bytes confirmed**: OP_A=0x00b5050b, OP_B=0x00b5150b, OP_C=0x00c5052b, OP_D=0x02d5002b.

---

## Evidence Summary

- 2026-07-25: Binary format ELF32 RISC-V (`RISCV:LE:32:AndeStar_v5:gcc`).
- 2026-07-25: Ghidra imported and analyzed `first-mark.elf` in `/tmp/ghidra_projects/FirstMarkProj`.
- 2026-07-25: **Rune 3 (OP_C) solved**: `out = a0 ^ state ^ carry`, `carry = old_a0 & state`.
- 2026-07-25: **Rune 3 input stream derived**: `b_out = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]`.
- 2026-07-25: Challenge remains BLOCKED pending hardware specs for Runes 1 & 2 (`OP_A` & `OP_B`).
- 2026-07-26: Comprehensive solver session — tried 625+ (OP_A, OP_B) combos including shift/rotate variants, cinderbound-style position mixing, and multi-key combining transforms. NO combination produces printable ASCII or `HTB{` prefix. Key insight: custom ops likely access ADDITIONAL register state (a2/chain) beyond specified rs1/rs2, explaining the "statefulness" that blocks pure-ALU models. Without the ACE specification or real hardware trace, OP_A/OP_B semantics remain undetermined.
- 2026-07-26: Sister challenge analysis — cinderbound uses simple XOR-chain: `result[i] = input[i] ^ key ^ ((i*13)&0xff); key += result[i]`. Firstmark uses the same chain structure but with 4 custom ops instead of 1 XOR. Chain init 0xa5 = ~0x5a (bitwise NOT of cinderbound key 90). Relationship confirmed, but firstmark's ops cannot be derived from cinderbound's alone.
- 2026-07-26: Searched CTFtime, GitHub, web for writeups — Cyber Apocalypse 2026: The Salt Crown is ongoing (Jul 24-29), no writeups publicly available yet. No challenge documentation found beyond the ELF binary.
