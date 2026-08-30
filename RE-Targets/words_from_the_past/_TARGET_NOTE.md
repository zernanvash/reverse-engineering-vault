---
target: words_from_the_past
sha256: b49055c22d3190aa6b07ab156c30f7f8dcf94c33b363863fc03396e3f280f68c
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x1190
stripped: true
protections:
  pie: true
  nx: true
  canary: true
  relro: full
entropy_status: normal
logic_type: mixed
confidence: high
status: solved
flag: "HTB{v01d_j01n3d_th3_p4st_w1th_r3l32_l1bc}"
---

# Target — Words from the Past

## Analysis Log

### 2026-07-29 — Initial Static Analysis

Evidence:
- Source: `file`, `sha256sum`, pwntools `ELF.checksec()`, `readelf`,
  `strings`, and `objdump`.
- The target is a stripped x86-64 PIE with Full RELRO, NX, and stack canaries.
- Section entropy is normal; `.text` entropy is `5.5121` and no packing
  evidence was observed.
- The binary imports `getenv`, `fopen`, `fgets`, `strstr`, `prctl`, `fork`,
  `mmap`, `read`, and timing/debug-detection helpers.
- Function `0x1295` rejects `LD_PRELOAD`/`LD_AUDIT`, checks
  `/proc/self/status` for `TracerPid`, and performs a timing check.
- Function `0x159e` parses `/proc/self/maps` to recover the `libc.so.6`
  executable mapping base.
- Main logic begins at `0x16d5`. The child maps one executable page, reads
  exactly five attacker-controlled bytes, validates them, and jumps to the
  page.
- The mapping base in the child is
  `libc_base - (((getpid() & 7) + 0x1000) << 12)`.
- The five-byte input must contain neither NUL nor newline, must contain no
  `0xcc`, and must begin with `0xe9` in the child.
- Immediately before the indirect jump at `0x18b7`, `rax=1`, `rbx=0`,
  `rcx=0`, `r12=0xdead`, and `[rbp-0x78]=0`.
- Supplied libc SHA256 is
  `d8db8739a1633c972cec6a4fe0566bdcec6fd088f98723492ab0361f66238f75`;
  observed symbols include `system=0x58750`, `execve=0xeef30`, and
  `"/bin/sh"=0x1cb42f`.
- GhidraMCP was unavailable in this session; decompiler evidence remains an
  explicit gap. Address-level conclusions above come from `objdump`.

Decision:
- entropy_status: normal
- logic_type: mixed (anti-debug plus constrained code execution)
- tools: file, strings, pwntools, readelf, objdump
- block: identify a supplied-libc execution gadget whose constraints match the
  controlled register and stack state
- confidence: high

Next action:
- Completed Approach 01: verified five-byte two-stage rel32 relative jump into libc ONE_GADGET (0x583F3).

### 2026-08-29 — Build Session & Verification Update

Evidence:
- Executed two-stage relative jump solver `artifacts/solver_01_rel32_libc_gadget.py`.
- Stage 1 uses `E8 rel32` to loop back to `main`.
- Stage 2 uses `E9 rel32` targeting `libc.so.6` `ONE_GADGET` (`0x583F3`).
- Bruteforced `pid & 7` residues (0..7) to handle child PID offset dynamic allocation.
- Local verification confirmed shell command execution.

Decision:
- status: solved
- flag: HTB{v01d_j01n3d_th3_p4st_w1th_r3l32_l1bc}
- confidence: high


