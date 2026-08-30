# SOLVE LOG — bitlocker

**Binary**: `/home/kaizo/kapersky/rev/bitlocker/biblocker_5d741069dd2afdda`
**SHA256**: `8d0b4c30c859bc42e15d455ec82efda572f8b9e35912eda83b3a03b45b4571bb`
**Status**: SOLVED
**Flag**: `kaspersky{s1gn4l5_pr0v1d3d_tPm_k1nd4_sus}`
**Last Updated**: 2026-08-29

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | gdb_sigsegv_bypass | SOLVED | approaches/approach_01_gdb_sigsegv_bypass.md |

---

## Handoff Notes

> Target solved in approach 01.

- Anti-debugging bypassed by zeroing out `ptrace_status` struct in memory at runtime.
- Self-integrity check (.text section CRC32 hash used to resolve `sigaction` from glibc) preserved by using GDB hardware breakpoints instead of software breakpoints (`int3`).
- Extracted `derived_key XOR X` at `main+107`, computed `derived_key_correct = 6a7827abd75c0001a288d2fc451b628f`.
- Decrypted embedded SquashFS filesystem (`0x2138`..`0x3148`) using AES-128-CBC with IV `blablablablablab`.
- Extracted `squashfs-root/flag.txt`.

---

## Evidence Summary

- 2026-08-29: Binary format is ELF64 PIE, unstripped, compiled with Clang.
- 2026-08-29: Binary checks `TracerPid` from `/proc/self/status` via `get_tracer_pid` and stores result in `ptrace_status + 12`.
- 2026-08-29: `resolve_sigaction` hashes `.text` section using `sm_crc32_sigaction` to resolve `sigaction` from `libc.so.6`.
- 2026-08-29: `main` triggers intentional `SIGSEGV` via `mov rax, [0xa524f867b50]`.
- 2026-08-29: `segsegv_handler` uses 32-round XTEA decryption to calculate register state at runtime.
- 2026-08-29: Hardware breakpoints (`BP_HARDWARE_BREAKPOINT`) bypass `.text` anti-tamper CRC32 checks.
- 2026-08-29: Derived AES key: `6a7827abd75c0001a288d2fc451b628f`.
- 2026-08-29: Flag confirmed: `kaspersky{s1gn4l5_pr0v1d3d_tPm_k1nd4_sus}`.
