# Approach 01 — Stdout Leak and Stderr FSOP

**Slug**: stdout_leak_stderr_fsop  
**Status**: SOLVED  
**Confidence**: HIGH  
**Estimated Time**: 30 min  
**Tier**: 2  
**Tools**: Python, pwntools, supplied glibc, GDB, optional GhidraMCP

---

## Evidence Basis

- `main` disassembly at `0x1206..0x1215`: calls
  `scanf("%40s", stdout)`.
- `main` disassembly at `0x121a..0x1229`: calls `printf` after stdout has been
  corrupted, creating an immediate FILE-processing opportunity.
- `main` disassembly at `0x1238..0x1247`: calls
  `scanf("%224s", stderr)`.
- The supplied glibc exports `_IO_2_1_stderr_` as a 224-byte object, so the
  second write covers its entire `_IO_FILE_plus`, including the vtable pointer.
- Full RELRO blocks a GOT overwrite and glibc 2.39 has no usable malloc/free
  hooks.
- Supplied-libc symbols provide a permitted `_IO_wfile_jumps` table and
  `system`, but the precise wide-data construction has not yet been observed
  dynamically and must not be guessed.
- GhidraMCP decompiled `main` at `0x1011a9` and confirmed both scan
  destinations, their ordering around the second `printf`, and XREFs to the
  `%40s` and `%224s` format strings.

---

## Strategy

Use the 40-byte stdout overwrite to place a minimally corrupted FILE state that
causes the following `printf` to disclose a libc pointer while keeping input
processing alive. Derive the supplied libc base from a locally verified symbol
delta. Then use the exact 224-byte stderr overwrite to build a glibc 2.39-valid
FSOP object: retain a vtable pointer accepted by `_IO_vtable_check`, use
attacker-controlled fields within the overwritten stderr region for any fake
wide-data/vtable state, and arrange for exit-time stream processing to invoke a
verified target such as `system` with a controlled argument. Establish every
internal structure offset and trigger predicate against the supplied libc
before remote use.

---

## Steps

1. Read `_SOLVE_LOG.md`, this file, and any listed `*_FAILED.md` in full.
2. Prefer the complete agy handoff. Include both exact scanf destinations and
   widths, operation order, supplied libc symbols, artifact paths, local-first
   requirement, and source-integrity rule.
3. Save the implementation before running as
   `artifacts/solver_01_stdout_leak_stderr_fsop.py`.
4. Launch locally with the exact supplied loader and library path.
5. Construct the first payload within the exact `%40s` bound. Confirm under
   GDB which stdout fields are changed and capture the bytes emitted by the
   following `printf`.
6. Identify the leaked pointer and establish its exact supplied-libc delta
   using `/proc/<pid>/maps` or GDB. Do not import a delta from another build.
7. Inspect the supplied libc's `_IO_FILE`, `_IO_wide_data`, and permitted jump
   table layouts. Record exact offsets used by the payload.
8. Construct exactly 224 bytes for stderr. Respect glibc 2.39 vtable
   validation and all exit-flush predicates; do not point the primary FILE
   vtable at writable memory.
9. Verify the control transfer locally with a deterministic command such as
   `echo EMPTINESS_MACHINE_PWNED`.
10. Only after local verification, connect to `154.57.164.67:30121`, retrieve
    the exact flag, and verify its observed format.
11. Read every created/modified file and independently rerun local and remote
    verification before marking the target solved.

---

## Expected Output

A reproducible libc disclosure, a locally verified FSOP control transfer under
the supplied glibc 2.39, and then the exact remote challenge flag. The flag
format is unknown until observed.

---

## Abort Criteria

- No 40-byte stdout state causes a parseable disclosure while reaching the
  second scanf.
- `%224s` cannot represent the required bytes because a verified delimiter byte
  terminates the conversion before the necessary field.
- Glibc 2.39 vtable validation rejects every evidence-backed stderr
  construction for this approach.
- Exit-time processing never reaches the controlled call target.
- Context is running low without a locally reproducible payload.

If aborted, write
`approaches/approach_01_stdout_leak_stderr_fsop_FAILED.md`, update the solve log,
and stop without starting Approach 02.

---

## Implementation Route

agy produced a set of saved stdout-leak and GDB experiments, then timed out
without a final response. Its partial FSOP test leaked libc but produced no
shell. Direct review found two specific issues: the wide write pointer was not
greater than the wide write base, so exit skipped the stream, and the command's
leading byte set `_IO_UNBUFFERED`, causing `_IO_wdoallocbuf` to bypass the fake
wide-vtable call. The documented direct fallback corrected those issues within
this same approach.

## Verified Result

- Final artifact: `artifacts/solver_01_stdout_leak_stderr_fsop.py`
- Solver SHA256:
  `7abc51fe79995e6572b7512eb10cee6f32250a1779e0380586a6c199202749cf`
- Stdout disclosure target: `_IO_wfile_jumps`, libc offset `0x202228`
- Fake wide data: `stderr-0x10`
- Wide write base/ptr aliases: `stderr+0x08 = 0`,
  `stderr+0x10 = 1`
- Fake wide vtable: `stderr+0x18`
- Fake `__doallocate` slot: `stderr+0x80 = system`
- Validated primary vtable: `_IO_wfile_jumps`
- Controlled command: `dash`
- Local verification: `EMPTINESS_MACHINE_PWNED`
- Remote verification: two fresh connections returned
  `HTB{f4ll1ng_4_th3_pr0m1s3_0f_th3_3mptin355_m4ch1ne :)_ec48bb29f4d0691deabcdcc259f8743b}`
