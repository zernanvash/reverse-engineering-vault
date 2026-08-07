# SOLVE LOG — words_from_the_past

**Binary**: `/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/words_from_the_past/words_from_the_past`  
**SHA256**: `b49055c22d3190aa6b07ab156c30f7f8dcf94c33b363863fc03396e3f280f68c`  
**Status**: IN_PROGRESS  
**Flag**:  
**Last Updated**: 2026-07-29

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | rel32_libc_gadget | PENDING | `approaches/approach_01_rel32_libc_gadget.md` |

---

## Handoff Notes

> Read this before executing the approach.

- This is a new target; there are no failed approaches.
- The program provides only five executable bytes.
- In the child, byte 0 must be `0xe9`, so the intended primitive is a near
  relative jump with a four-byte signed displacement.
- The page is mapped below libc at a distance controlled by `getpid() & 7`.
  A solver must account for all eight residues rather than assume one.
- All five bytes must be nonzero and not newline; none may equal `0xcc`.
- The Build session must activate `/home/kaizo/reversing-env/bin/activate`,
  delegate implementation to agy first, save artifacts before execution, and
  independently verify locally and remotely.
- GhidraMCP was not exposed during PLAN. If it becomes available in BUILD,
  decompile `0x16d5`, `0x1295`, and `0x159e` to confirm the objdump-derived
  topology before relying on it.

---

## Evidence Summary

- 2026-07-29: ELF64 x86-64 PIE, stripped, Full RELRO, NX, canary.
- 2026-07-29: Entry point is `0x1190`; main logic begins at `0x16d5`.
- 2026-07-29: Child mapping is
  `libc_base - (((pid & 7) + 0x1000) << 12)`.
- 2026-07-29: `read(0, mapping, 5)` must return all five bytes.
- 2026-07-29: Validators require bytes 0–4 to be non-NUL/non-newline, reject
  `0xcc`, and require byte 0 to equal `0xe9`.
- 2026-07-29: Before `jmp rdx`, the binary establishes `rax=1`, `rbx=0`,
  `rcx=0`, `r12=0xdead`, and a zero qword at `[rbp-0x78]`.
- 2026-07-29: Supplied libc offsets include `system=0x58750`,
  `execve=0xeef30`, and `"/bin/sh"=0x1cb42f`.

