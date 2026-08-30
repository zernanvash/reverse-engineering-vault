# Approach 01 — Native C Harness VM Emulation & Brute-Force — FAILED

**Original Plan**: `approaches/approach_01_c_harness_bruteforce.md`  
**Date**: 2026-08-29  
**Time Spent**: ~15 min  
**Failure Reason**: Exhaustive 24-bit space search (0x000000 to 0xffffff) failed to produce a match for target[0] (0x264d7b93).  

---

## What Was Done

### Commands Run

```bash
gcc -O3 RE-Targets/cimple/artifacts/flag_solver.c -o RE-Targets/cimple/artifacts/flag_solver
./RE-Targets/cimple/artifacts/flag_solver
```

### Scripts Used

- `artifacts/flag_solver.c` — C JIT VM harness invoking `CimpleNative_decompressed_sec1.bin` MS ABI functions via `mmap`.

---

## Evidence Discovered During This Attempt

- The 24-bit input model `val` for block 0 did not match target `0x264d7b93`.
- Memory initialization or initial `r2` state value (`4`) assumed in `flag_solver.c` may be incomplete or mismatched with the full .NET launcher's VM initialization phase.
- Further decompilation of the .NET VM interpreter loop in `CimpleManaged.dll` is required to verify exact register/memory setup prior to loop execution.

---

## Why It Failed

The assumed initial memory state or block 0 initial state in `flag_solver.c` does not match the true initial state established by `CimpleManaged.dll` before the VM loop starts.

---

## What Not to Repeat

- Do not attempt 24-bit brute-force with the current hardcoded memory initialization parameters without re-verifying the full bytecode initialization sequence from `CimpleManaged.dll`.

---

## Intelligence for the Next Approach

- Re-examine `artifacts/bytecode_disasm.txt` starting at address `0x0` to trace all `STORE_MEM32` and initial register loading operations performed by the VM before the block loop.
