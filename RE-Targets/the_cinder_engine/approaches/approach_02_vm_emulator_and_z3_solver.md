# Approach 02 — VM Emulator & Z3 Constraint Solver

**Slug**: vm_emulator_and_z3_solver
**Status**: PENDING
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, Z3

---

## Evidence Basis

- Disassembly from Approach 01 reveals exact VM operations performed on user input.
- VM registers and memory operations are deterministic and 32-bit width.
- Flag input is read via `IN_BYTE` (`0xe0`) into VM registers or memory.

---

## Strategy

Write a Python VM emulator/symbolic solver using Z3 to trace execution from the disassembled instructions, generate BitVec constraints for input bytes, and solve for the exact flag string `HTB{...}`.

---

## Steps

1. Implement Python execution/Z3 symbolic emulator for the 18 VM opcodes.
2. Load ROM bytecode into symbolic emulator.
3. Symbolize `IN_BYTE` results as 8-bit Z3 BitVecs with printable ASCII bounds.
4. Execute ROM instructions until exit or compare instruction.
5. Collect constraints and solve using Z3.
6. Verify candidate flag against the original `cinder` ELF binary.

---

## Expected Output

Extracted flag string `HTB{...}` verified by executing `cinder`.

---

## Abort Criteria

- VM logic uses complex cryptographic functions (e.g. SHA-256) unsuitable for direct Z3 solving without key recovery.
