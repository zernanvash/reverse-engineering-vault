# Approach 01 — Dynamic GDB Hardware Breakpoint & SIGSEGV Signal Handler Bypass

**Slug**: gdb_sigsegv_bypass
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 3
**Tools**: GDB, Python (pwntools/pycryptodome), unsquashfs

---

## Evidence Basis

- `check_tracer` calls `get_tracer_pid()` to inspect `/proc/self/status` for `TracerPid`.
- `resolve_sigaction` calculates CRC32 of `.text` to dynamically resolve `sigaction` from `libc.so.6`. Software breakpoints in `.text` modify memory bytes and break CRC32 evaluation.
- `main` triggers intentional `SIGSEGV` at `mov rax, [0xa524f867b50]` which is caught by `segsegv_handler` to decrypt runtime register values via XTEA.
- `derived_key XOR X` is compared against `target_key` at `main+107`.
- The binary decrypts an embedded SquashFS image using AES-128-CBC with IV `blablablablablab`.

---

## Strategy

1. Run GDB using hardware breakpoints (`BP_HARDWARE_BREAKPOINT`) to prevent modifying `.text` memory bytes (preserving the CRC32 hash).
2. Intercept `check_tracer` and `init` at runtime to clear `ptrace_status` memory (`0x8980`..`0x89c0`).
3. Intercept `main+43` to bypass `getuid()` / `argc` root checks (`$ebp = 2`, `$eax = 0`).
4. Allow `segsegv_handler` to execute natively under GDB (`handle SIGSEGV pass noprint nostop`).
5. Break at `main+107` to read `derived_key_dummy XOR X`.
6. Calculate `X` and `derived_key_correct = target_key XOR X`.
7. Decrypt embedded SquashFS blob using Python `Crypto.Cipher.AES` and unpack flag from `squashfs-root/flag.txt`.

---

## Steps

1. Create GDB Python script `artifacts/run_hw.py` with 3 hardware breakpoints.
2. Execute GDB in batch mode.
3. Compute correct AES key in `artifacts/solve.py`.
4. Decrypt and extract `kaspersky{s1gn4l5_pr0v1d3d_tPm_k1nd4_sus}`.

---

## Expected Output

Flag string formatted as `kaspersky{...}`.

---

## Result

- Solved! Flag: `kaspersky{s1gn4l5_pr0v1d3d_tPm_k1nd4_sus}`
