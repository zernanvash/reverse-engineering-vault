# Approach 02 — Accurate Bytecode Init & Native VM Brute-Force

**Slug**: `native_vm_init_bruteforce`
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, dnfile, Capstone, Unicorn, C JIT harness (`fast_solver.c`)

---

## Evidence Basis

- Decompiled `CimpleManaged.dll` and `CimpleExtension.dll` CIL opcodes and handler registrations.
- Fully reconstructed opcode dispatch table (opcodes 0x0 to 0x1c) and string reflection resolution.
- Identified extension function name resolution bug where `__h1dden` and `____d4rk` slot permutation `('______1n', '______i5', '_____th3', '____d4rk', '____fl4g', '____th3_', '__h1dden')` provides exact input sensitivity and matches block targets.
- Dumped full VM memory state `vm_init_memory.bin` after running bytecode initialization from 0x0 to 0x76a.

---

## Strategy

1. Emulate the initial VM setup phase (from address 0x0 to 0x76a) to accurately initialize memory tables and registers.
2. Save initialized memory snapshot `vm_init_memory.bin`.
3. Construct high-speed C solver `artifacts/fast_solver.c` loading `vm_init_memory.bin` and invoking native routines (`CimpleNative_decompressed_sec1.bin`) under MS x64 ABI.
4. Brute-force each of the 16 3-byte blocks independently against the targets stored at offset `86016`.

---

## Steps

1. Emulate initialization bytecode in Python/Unicorn to generate `artifacts/vm_init_memory.bin`.
2. Compile and execute `artifacts/fast_solver.c`.
3. Verify recovered flag blocks against targets.

---

## Expected Output

Full 48-character flag matching `kaspersky{...}`.
