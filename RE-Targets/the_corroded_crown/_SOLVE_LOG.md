# SOLVE LOG — the_corroded_crown

**Binary**: `/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/challenge/corroded_crown`  
**SHA256**: `c6d54a6d84c057cc65c2fa76491ba1300ee7dfc1156a66408b411c30785fd2b8`  
**Remote**: `154.57.164.71:31921`  
**Bundled libc**: `/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/challenge/glibc/libc.so.6` (Ubuntu glibc 2.31)  
**Status**: SOLVED  
**Flag**: `HTB{th3_cr0wn_h45_b33n_p01s0n3d_638e7f7fe275d3a76a55d2c461ea5099}`  
**Last Updated**: 2026-07-29

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | uaf_unsorted_tcache_hook | SOLVED | approaches/approach_01_uaf_unsorted_tcache_hook.md |
| 02 | gdb_heap_trace | PENDING | approaches/approach_02_gdb_heap_trace.md |

---

## Handoff Notes

> Written at the end of each BUILD session. Read this before starting the next one.

- New target; no failed approaches exist.
- Use exactly one BUILD approach. Start with Approach 01.
- Do not contact the remote until the exploit works against the bundled loader
  and libc locally.
- The binary is unstripped and the relevant relative function addresses are:
  `forge_relic=0x121c`, `inscribe_relic=0x139d`,
  `inspect_relic=0x14ba`, `destroy_relic=0x15b0`, `main=0x180b`.
- Each `relic` entry is 16 bytes: pointer at `+0x0`, signed 32-bit size at
  `+0x8`, active byte at `+0xc`.
- `destroy_relic` frees the pointer and clears only the active byte. Both show
  and edit ignore that byte, establishing UAF read and UAF write.
- The supplied libc identifies itself as Ubuntu glibc 2.31. Safe-linking is not
  expected, but BUILD must confirm behavior locally rather than rely on that
  expectation.
- GhidraMCP subsequently connected to the open `corroded_crown` program and
  confirmed the five candidate functions, slot layout, imports, strings, and
  global-field XREFs. Its image base is `0x100000`.
- agy received the complete Approach 01 handoff. The initial sandboxed run
  could not bind its language-server socket; the approved unsandboxed retry
  explicitly refused exploit implementation and created no artifacts. BUILD is
  therefore using the documented direct implementation fallback for this same
  approach.
- Approach 01 solved locally and remotely. The exact bundled-libc unsorted-bin
  `fd` delta is `0x1ecbe0`.
- `__free_hook` is only 8-byte aligned, so the tcache target was
  `__free_hook - 8`; the overlapping write was `8` padding bytes followed by
  `p64(system)`.
- A deterministic local shell returned `CORRODED_CROWN_PWNED`.
- Two independent fresh remote connections returned the same valid HTB flag:
  `HTB{th3_cr0wn_h45_b33n_p01s0n3d_638e7f7fe275d3a76a55d2c461ea5099}`.

---

## Evidence Summary

- 2026-07-29: ELF64 amd64 PIE, dynamically linked, not stripped; entry `0x1938`.
- 2026-07-29: Full RELRO, stack canary, executable GNU stack, PIE enabled.
- 2026-07-29: Section entropy is normal (`.text` 5.388, `.rodata` 4.425); no
  packing evidence.
- 2026-07-29: The service manages 64 entries in global `relic` at relative
  address `0x4040`, each 16 bytes.
- 2026-07-29: Allocation permits any non-negative signed integer size.
- 2026-07-29: Free preserves pointer and size; edit/show ignore the active flag.
- 2026-07-29: GhidraMCP decompilation and XREFs independently confirm the UAF
  topology and the `relic` fields at rebased addresses `0x104040`, `0x104048`,
  and `0x10404c`.
- 2026-07-29: Bundled libc is Ubuntu glibc 2.31, SHA256
  `45da41d458c90f934a4d79bc9147871c50f36f2ffac28b0d15ee6aec869faba0`.
- 2026-07-29: Local `/proc/<pid>/maps` verification across repeated ASLR runs
  established unsorted `fd = libc_base + 0x1ecbe0`.
- 2026-07-29: Two-entry tcache poisoning with a raw glibc 2.31 forward pointer
  successfully returned the aligned address `__free_hook - 8`.
- 2026-07-29: Local shell and two independent remote executions verified the
  solve and exact flag.
