# SOLVE LOG — firstmark

**Binary**: `first-mark.elf` (`/home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf`)
**SHA256**: `0d97b9a2c628bddc6ad2fd06de0572e0beea2e7959e0e4443bd38386b5612dec`
**Status**: IN_PROGRESS
**Flag**: (unverified; blocked on custom RISC-V hardware opcode semantics)
**Last Updated**: 2026-08-14

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | static_custom_op_reversal | FAILED | approaches/approach_01_static_custom_op_reversal_FAILED.md |
| 02 | dynamic_emulator | FAILED | approaches/approach_02_dynamic_emulator_FAILED.md |
| 03 | flag_input_model | FAILED | approaches/approach_03_flag_input_model_FAILED.md |
| 04 | veylen_rune3_inversion | SOLVED (Rune 3) | (discovered during analysis) |
| 05 | comprehensive_solver | FAILED | (inline analysis) |
| 06 | chain_hidden_state_models | FAILED | approaches/approach_06_chain_hidden_state_models_FAILED.md |
| 07 | agy_company_hint_solver | FAILED | approaches/approach_07_agy_company_hint_solver_FAILED.md |
| 08 | rotate_model_rol_ror | FAILED | approaches/approach_08_rotate_model_rol_ror_FAILED.md |
| 09 | company_fields | FAILED | approaches/approach_09_company_fields_FAILED.md |
| 10 | sister_challenge_chain_analysis | FAILED | approaches/approach_10_sister_challenge_chain_analysis_FAILED.md |

---

## Handoff Notes

> **BUILD SESSION 2026-08-14 SUMMARY**:
> - Executed Approach 10 (`sister_challenge_chain_analysis`).
> - Extracted full disassembly of `first-mark.elf` and rodata constants:
>   - `KEY1`: `[0x03, 0x07, 0x01, 0x05, 0x02, 0x06, 0x04, 0x00, ...]`
>   - `KEY2`: `[0x03, 0x02, 0x03, 0x02, 0x05, 0x07, 0x02, 0x03, ...]`
>   - `KEY3`: `[0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59, ...]`
>   - Text: `" keep your steel"`
> - Analyzed sister challenge `cinderbound` key-mixing relation (`key = 90` / `0x5a` vs initial state `0xa5`).
> - Modeled transformations in `artifacts/solver_10_sister_chain.py`; static reversal without custom RISC-V hardware coprocessor specs remains mathematically underconstrained for `OP_A` & `OP_B`.
> - Approach 10 marked FAILED.

---

## Evidence Summary

- 2026-07-25: Binary format ELF32 RISC-V (`rv32i2p1_m2p0_zmmul1p0`).
- 2026-07-25: **Rune 3 (OP_C) solved**: `out = a0 ^ state ^ carry`, `carry = old_a0 & state`.
- 2026-07-25: **Rune 3 input stream derived**: `a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]`.
- 2026-07-28: Confirmed `.riscv.attributes` declares zero custom ACE extensions; custom instructions `CUSTOM-0` / `CUSTOM-1` were added via `.word` directives.
- 2026-08-14: Disassembled ELF `.text` loop and extracted `.rodata` key tables. Sister challenge analysis confirms link between `cinderbound` (`key=90` / `0x5a`) and `firstmark` (`a2=0xa5`).
