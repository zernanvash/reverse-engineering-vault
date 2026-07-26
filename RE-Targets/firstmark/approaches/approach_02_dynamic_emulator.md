# Approach 02 — Dynamic Emulation with Custom Ops

**Slug**: dynamic_emulator
**Status**: PENDING
**Confidence**: MEDIUM
**Estimated Time**: 1-2 hours
**Tier**: 3
**Tools**: Python, custom RISC-V emulator

---

## Evidence Basis

- Ghidra disassembly: full validate function at 0xd0 with instruction-byte encoding confirmed
- Key data tables correct: key1 (selector table), key2 (XOR data), key3 (target/output), text
- Cinderbound solver confirms 16-byte target + chain update pattern is solvable with simple ops
- No static analysis can determine the custom op behaviors — only runtime execution can
- No RISC-V toolchain available (sudo blocked, qemu-user not installed)

---

## Strategy

Write a minimal Python RISC-V emulator that implements only the 32 instructions used in the validate function, plus the 4 custom instructions as configurable operations. Run the emulator with the binary's .text bytes and .rodata, and test each candidate operation assignment. For each assignment where the output bytes are all printable, print the result as a candidate flag.

---

## Steps

1. Implement a minimal RV32I emulator in Python (register file, load/store byte, ADDI, AUIPC, BLT, JALR, etc.)
2. Load .text, .rodata sections from the ELF binary into emulated memory
3. The 4 custom instructions are initially UNKNOWN — implement each as a function pointer
4. For each candidate operation assignment (8 for OP_A × 1 for OP_B × 1 for OP_C), run emulator
5. OP_D behavior is UNKNOWN — try 3 models: (a) output to stdout, (b) comparison (halt on fail), (c) XOR result with key3
6. Find all assignments where the 16-byte output is all-printable ASCII
7. Manually review output candidates for `HTB{...}` pattern
8. If found, verify by checking the output is self-consistent (input that produces the readable flag IS the flag)

---

## Expected Output

A 16-byte flag string starting with `HTB{` and ending with `}`, verified as the correct input to the validate function.

---

## Abort Criteria

- Emulator implementation reveals the custom ops are stateful (hardware-dependent) and cannot be determined
- All operation assignments still fail to produce a flag (suggesting the model is wrong)
- Emulation runs into unsupported instructions (like CSR ops or compressed instructions)
