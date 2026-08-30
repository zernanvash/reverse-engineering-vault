# Approach 01 — VM Bytecode Tracing & Flag Verification — SOLVED

**Original Plan**: approaches/approach_01_vm_disasm_trace.md
**Date**: 2026-08-14
**Time Spent**: 10 min
**Status**: SOLVED

---

## Evidence & Solution Summary

- Target downloaded from `https://crackmes.one/download/crackme/6a79adce05a9e80a90724338` (LvHatpruple's Maze by LvHa).
- PE64 executable with custom protector single section `.lvha` at image base `0x140000000`.
- Entry point at `0x51b69` executes a custom 64-bit bytecode Virtual Machine.
- Flag verified: `LvHa{LvHa-bin2bin-vm}`
