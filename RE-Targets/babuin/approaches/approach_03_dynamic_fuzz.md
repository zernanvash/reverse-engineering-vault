# Approach 03 — Dynamic Fuzz + GDB Trace

**Slug**: dynamic_fuzz
**Status**: PENDING
**Confidence**: MEDIUM
**Estimated Time**: 20 min
**Tier**: 3
**Tools**: Python, GDB, strace, ltrace

---

## Evidence Basis

- Guards 200/256 but parser `parseBlock` recursion on indent has no explicit limit (tested 200 depth no crash, 300 timeout).
- Builtins `repeat`, `join`, `range`, `split`, `slice`, `insert` handle user sizes with `checkAllocation(1GB)` but overflow of `size_t` before check possible.
- No `strcpy`/`gets` in source, but need to fuzz.

---

## Strategy

Fuzz Babuin programs covering all builtins, run under GDB with `run` and `bt`, and strace to catch SIGSEGV. Use `rtk` wrappers.

---

## Steps

1. Generate 500 random programs with varied sizes and nesting.
2. Run each under `timeout 2 babuin /tmp/a.bbn`, log crashes.
3. On crash, `gdb --args babuin /tmp/crash.bbn` with breakpoints at `fail`, `checkAllocation`.

---

## Expected Output

Crash with controllable RIP → ROP.

---

## Abort Criteria

- 0 crashes after 500 → no trivial memory corruption.

