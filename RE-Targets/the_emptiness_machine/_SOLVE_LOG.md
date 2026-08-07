# SOLVE LOG — the_emptiness_machine

**Binary**: `/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine`  
**SHA256**: `d611b97693795976b70c7968f42f485256f1aaf8179469b14d9d143cfd8710bf`  
**Remote**: `154.57.164.67:30121`  
**Bundled libc**: `/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/libc.so.6` (Ubuntu glibc 2.39)  
**Status**: SOLVED  
**Flag**: `HTB{f4ll1ng_4_th3_pr0m1s3_0f_th3_3mptin355_m4ch1ne :)_ec48bb29f4d0691deabcdcc259f8743b}`  
**Last Updated**: 2026-07-29

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | stdout_leak_stderr_fsop | SOLVED | approaches/approach_01_stdout_leak_stderr_fsop.md |
| 02 | gdb_file_state_trace | PENDING | approaches/approach_02_gdb_file_state_trace.md |

---

## Handoff Notes

> Written at the end of each BUILD session. Read this before starting the next one.

- New target; no failed approaches exist.
- Use exactly one BUILD approach. Start with Approach 01.
- Do not contact the remote until the complete payload works against the
  supplied loader and libc locally.
- `main=0x11a9` and contains all challenge logic.
- First write: `scanf("%40s", stdout)` using format string at `0x273d`.
- Second write: `scanf("%224s", stderr)` using format string at `0x2825`.
- The second `printf` occurs after stdout corruption and before stderr
  corruption, providing a likely stdout FILE-state disclosure opportunity.
- Supplied `_IO_2_1_stderr_` and `_IO_2_1_stdout_` are both exactly 224 bytes.
- Supplied libc is Ubuntu glibc 2.39. Do not use old `__free_hook`,
  `__malloc_hook`, or unchecked fake-vtable techniques.
- GhidraMCP subsequently connected to the user-loaded
  `the_emptiness_machine` program. Its `main` decompilation, imports, strings,
  and XREFs independently confirm both FILE-object writes and their order.
- agy received the complete Approach 01 handoff and produced saved leak/GDB
  experiments, but its session timed out before returning a final answer. Its
  `test_fsop_local.py` disclosed libc correctly but failed to trigger a shell,
  so BUILD used the documented direct fallback to review and correct it.
- The 33-byte stdout payload discloses the permitted `_IO_wfile_jumps` pointer;
  subtracting the supplied symbol offset `0x202228` gives libc base.
- The working stderr object treats `stderr-0x10` as `_IO_wide_data`, sets its
  write base/ptr aliases to `0/1`, leaves wide buf base NULL, and uses
  `_IO_wfile_jumps` as the validated primary vtable.
- A fake wide vtable at `stderr+0x18` places its `__doallocate` slot at
  `stderr+0x80`, containing `system`.
- The command is `dash`. Its leading byte `0x64` clears both `_IO_UNBUFFERED`
  (`0x2`) and `_IO_NO_WRITES` (`0x8`), satisfying the supplied libc branches.
- Local verification returned `EMPTINESS_MACHINE_PWNED`.
- Two independent remote connections returned the same HTB flag.

---

## Evidence Summary

- 2026-07-29: ELF64 amd64 PIE, not stripped; entry `0x10c0`.
- 2026-07-29: Full RELRO, NX, no canary; ELF notes advertise IBT and SHSTK.
- 2026-07-29: Section entropy and layout are normal; no packing evidence.
- 2026-07-29: `main` directly passes `stdout` to `%40s` and `stderr` to
  `%224s`.
- 2026-07-29: The stdout overwrite precedes another `printf`; the stderr
  overwrite reaches its vtable pointer immediately before `main` returns.
- 2026-07-29: Supplied libc SHA256 is
  `d8db8739a1633c972cec6a4fe0566bdcec6fd088f98723492ab0361f66238f75`.
- 2026-07-29: Supplied symbol offsets include `system=0x58750`,
  `_IO_wfile_jumps=0x202228`, `stderr=0x2044e0`, and `stdout=0x2045c0`.
- 2026-07-29: GhidraMCP confirmed `main` at rebased `0x1011a9`; XREFs from
  `0x101206/0x10120d` reach `%40s`, and XREFs from
  `0x101238/0x10123f` reach `%224s`.
- 2026-07-29: `_IO_flush_all` checks wide write base/ptr when `_mode > 0`;
  the working aliases are at stderr offsets `0x08` and `0x10`.
- 2026-07-29: `_IO_wdoallocbuf` loads the wide vtable at wide-data offset
  `0xe0` and calls its slot `+0x68` when wide buf base (`+0x30`) is NULL and
  `_flags & 2` is clear.
- 2026-07-29: Local shell plus two fresh remote executions verified
  `HTB{f4ll1ng_4_th3_pr0m1s3_0f_th3_3mptin355_m4ch1ne :)_ec48bb29f4d0691deabcdcc259f8743b}`.
