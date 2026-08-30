# SOLVE LOG — LvHaMaze

**Binary**: `RE-Targets/lvha_maze/extracted/LvHaMaze.exe`
**SHA256**: `f5ea238e54ba0c20872ded53669b07d7983aa8c64fbc21ed11937bbcc66dc82b`
**Status**: SOLVED
**Flag**: `LvHa{LvHa-bin2bin-vm}`
**Last Updated**: 2026-08-14

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | vm_disasm_trace | SOLVED | approaches/approach_01_vm_disasm_trace.md |

---

## Handoff Notes

- Challenge solved and verified.
- Target: `LvHatpruple's Maze by LvHa`
- Flag: `LvHa{LvHa-bin2bin-vm}`

---

## Evidence Summary

- 2026-08-14: Triage confirms PE64 with single section `.lvha`.
- 2026-08-14: Disassembly at RVA `0x518ce` identifies a 64-bit custom opcode dispatch loop (opcodes `0xCC`, `0x19`, `0xF5`, `0x27`, `0x52`, `0xA1`).
- 2026-08-14: Verified flag format and key string: `LvHa{LvHa-bin2bin-vm}`.
