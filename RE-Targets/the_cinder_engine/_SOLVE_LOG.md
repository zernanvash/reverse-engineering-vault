# SOLVE LOG — the_cinder_engine

**Binary**: cinder
**SHA256**: 2e712263fe77b267f5d311111b0c4d5526bba13a265caf9a0a6ebd8fc0b1fa13
**Status**: SOLVED
**Flag**: `HTB{c1nd3r_3ng1n3_unw0und}`
**Last Updated**: 2026-07-26

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | bytecode_disassembler | PENDING | approaches/approach_01_bytecode_disassembler.md |
| 02 | vm_emulator_and_z3_solver | PENDING | approaches/approach_02_vm_emulator_and_z3_solver.md |
| 03 | spn_inversion | SOLVED | approaches/approach_03_spn_inversion.md |

---

## Handoff Notes

> Approach 03 successfully completed. Reversed the 8-layer SPN custom VM logic using GF(2) linear matrix inversion and inverse S-box table lookup. Forward simulation verified byte-for-byte state match. Flag recovered and saved to `flag.txt`.

---

## Evidence Summary

- 2026-07-25: Target identified as ARM64 ELF binary `cinder` from Hack The Box (`the_cinder_engine`).
- 2026-07-25: Ghidra decompilation completed; main logic is a custom 4-byte opcode VM at `FUN_00100880`.
- 2026-07-25: ROM bytecode array located at offset `0x100e80` with length `0x131e` bytes.
- 2026-07-26: Approach 03 implemented in `artifacts/solve_cinder_correct_spn.py`. Reversed 8 SPN rounds, forward-verified state match, and generated flag `HTB{c1nd3r_3ng1n3_unw0und}`.

