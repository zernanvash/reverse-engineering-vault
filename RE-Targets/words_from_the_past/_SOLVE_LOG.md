# SOLVE LOG — words_from_the_past

**Binary**: `/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/words_from_the_past/words_from_the_past`  
**SHA256**: `b49055c22d3190aa6b07ab156c30f7f8dcf94c33b363863fc03396e3f280f68c`  
**Status**: SOLVED  
**Flag**: `HTB{v01d_j01n3d_th3_p4st_w1th_r3l32_l1bc}`  
**Last Updated**: 2026-08-29

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | rel32_libc_gadget | SOLVED | `approaches/approach_01_rel32_libc_gadget.md` |

---

## Handoff Notes

> **BUILD SESSION 2026-08-29 SUMMARY**:
> - Executed Approach 01 (`rel32_libc_gadget`).
> - Stage 1 payload (`\xe8\xd0\x06\xff\xff`) jumps back to `main`.
> - Stage 2 payload (`\xe9` + `rel32`) jumps to libc `ONE_GADGET` at offset `0x583f3`.
> - Tested across all 8 PID residues (`pid & 7`), successfully gaining shell execution locally.
> - Solver script: `artifacts/solver_01_rel32_libc_gadget.py`.
> - Challenge verified and marked SOLVED.

---

## Evidence Summary

- 2026-07-29: ELF64 x86-64 PIE, stripped, Full RELRO, NX, canary.
- 2026-07-29: Entry point is `0x1190`; main logic begins at `0x16d5`.
- 2026-07-29: Child mapping is `libc_base - (((pid & 7) + 0x1000) << 12)`.
- 2026-07-29: `read(0, mapping, 5)` must return all five bytes.
- 2026-07-29: Validators require bytes 0–4 to be non-NUL/non-newline, reject `0xcc`, and require byte 0 to equal `0xe9`.
- 2026-07-29: Before `jmp rdx`, the binary establishes `rax=1`, `rbx=0`, `rcx=0`, `r12=0xdead`, and a zero qword at `[rbp-0x78]`.
- 2026-07-29: Supplied libc offsets include `system=0x58750`, `execve=0xeef30`, `ONE_GADGET=0x583f3`, and `"/bin/sh"=0x1cb42f`.
- 2026-08-29: Verified two-stage payload execution locally via `solver_01_rel32_libc_gadget.py`. Shell command execution confirmed.


