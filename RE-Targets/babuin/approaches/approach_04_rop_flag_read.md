# Approach 04 — ROP Flag Read (Static Audit)

**Slug**: rop_flag_read
**Status**: PENDING
**Confidence**: MEDIUM
**Estimated Time**: 30 min
**Tier**: 4
**Tools**: Python, Ghidra, ROPgadget, pwntools, base64

---

## Evidence Basis

- Static PIE 4.2M, canary, NX, PIE. Need leak + ROP.
- Potential audit targets: `builtinJoin` estimatedSize overflow, `builtinRepeat` allocation, `parser::readString` unterminated, `engine::evalBinary` etc.
- Flag at `/app/flag.txt` readable via `open`/`read`/`write` syscalls once RIP controlled.

---

## Strategy

Audit C++ for overflow, find gadget `pop rdi; ret` etc via ROPgadget, build chain `open("/app/flag.txt",0)` → `read` → `write(1, buf, 100)`. Deliver via base64 (or FD0 if >7KB). Use delayed `input` not needed for ROP (just output). Need canary leak via OOB read if needed.

---

## Steps

1. `ROPgadget --binary babuin` + `checksec` + Ghidra decomp of `tryCallBuiltin`.
2. Identify overflow, craft PoC locally to get shell or flag.
3. Remote exploit with base64 + `nc`.

---

## Expected Output

Flag `sasc{...}` or similar printed.

---

## Abort Criteria

- No overflow found after full audit → ABANDON.

