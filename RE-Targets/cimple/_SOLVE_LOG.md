# SOLVE LOG — cimple

**Binary**: `/home/kaizo/kapersky/rev/cimple/CimpleManaged_ac9bc4e10212783b.exe`  
**SHA256**: `77adcef5e3bea9066380b401b2258b102fe78231100a9da1f32ad10130bb9747`  
**Status**: SOLVED  
**Flag**: `kaspersky{1s_c1mpl3_s1mple_3n0ugh_1ab7d0159a87f}`  
**Last Updated**: 2026-08-30

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | c_harness_bruteforce | FAILED | approaches/approach_01_c_harness_bruteforce_FAILED.md |
| 02 | native_vm_init_bruteforce | SOLVED | approaches/approach_02_native_vm_init_bruteforce.md |

---

## Handoff Notes

> **BUILD SESSION 2026-08-30 SUMMARY**:
> - Re-analyzed full .NET and native VM interpreter dispatch loop, opcode table (opcodes 0..28), and memory layout.
> - Discovered that native export mapping slot permutation `('______1n', '______i5', '_____th3', '____d4rk', '____fl4g', '____th3_', '__h1dden')` was required to correctly route native function calls.
> - Captured initialized 1MB VM memory dump (`artifacts/vm_init_memory.bin`) at address 0x76a.
> - Created and executed high-performance C solver `artifacts/fast_solver.c` utilizing MS x64 ABI invocation of native routines from `CimpleNative_decompressed_sec1.bin`.
> - Successfully recovered all 16 3-byte blocks of the flag: `kaspersky{1s_c1mpl3_s1mple_3n0ugh_1ab7d0159a87f}`.

---

## Evidence Summary

- 2026-08-29: PE64 x86-64 executable containing .NET launcher and native execution extension `CimpleExtension.dll`.
- 2026-08-29: Native VM functions extracted: `func_1n`, `func_i5`, `func_th3`, `func_d4rk`, `func_fl4g`, `func_th3_`, `func_h1dden`.
- 2026-08-30: Traced full VM bytecode initialization sequence from 0x0 to 0x76a, establishing exact state for memory offsets 1536 (`0x019d7b31`), 1552 (`0x9cbc386c`), 1568 (`0xa73d50a8`), and 86016 (target array).
- 2026-08-30: Determined correct native function slot permutation and recovered full flag via `artifacts/fast_solver.c`.
