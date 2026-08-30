# Approach 01 — Native C Harness VM Emulation & Brute-Force

**Slug**: c_harness_bruteforce  
**Status**: IN_PROGRESS  
**Confidence**: HIGH  
**Estimated Time**: 15 min  
**Tier**: 2  
**Tools**: GCC, mmap, MS ABI function pointers, C  

---

## Evidence Basis

- Decompressed native VM section extracted to `artifacts/CimpleNative_decompressed_sec1.bin`.
- Exported helper functions mapped at relative offsets:
  - `func_1n` @ `0x1a80`
  - `func_i5` @ `0x1870`
  - `func_th3_` @ `0x1440`
  - `func_fl4g` @ `0x17c0`
  - `func_d4rk` @ `0x1c90`
  - `func_h1dden` @ `0x1920`
- Target array contains 16 32-bit hashes matching each of the 16 3-byte flag blocks.
- `flag_solver.c` implements `mmap` with `PROT_EXEC` calling native MS ABI handlers via `__attribute__((ms_abi))` function pointers.

---

## Strategy

Load `CimpleNative_decompressed_sec1.bin` into an executable memory region, initialize VM state registers, and loop through all 16 flag blocks. For each block, test 3-byte candidate values (prioritizing printable ASCII) through `run_iteration`, matching against the target hash array and propagating state register `r2`.

---

## Steps

1. Compile `artifacts/flag_solver.c` using `gcc -O3`.
2. Run `artifacts/flag_solver` binary to execute the JIT VM brute-force loop.
3. Collect output for each solved block (0..15).
4. Verify the concatenated 48-character flag.

---

## Expected Output

16 solved 3-byte blocks yielding the complete flag string (e.g. `KCTF{...}` or similar format).

---

## Abort Criteria

- Native handler execution crashes or produces non-deterministic results.
- Brute-force space does not match any target hash.
