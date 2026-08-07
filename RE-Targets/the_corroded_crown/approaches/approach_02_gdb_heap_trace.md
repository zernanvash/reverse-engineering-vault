# Approach 02 — GDB Heap-State Trace

**Slug**: gdb_heap_trace  
**Status**: PENDING  
**Confidence**: MEDIUM  
**Estimated Time**: 30 min  
**Tier**: 3  
**Tools**: GDB, bundled glibc, pwntools, optional GhidraMCP

---

## Evidence Basis

- Static disassembly establishes stale read/write access after free.
- The exact unsorted-bin leak delta and allocator state have not been observed
  dynamically.
- The binary ships with its matching glibc 2.31 loader and libc, permitting a
  reproducible local allocator trace.

---

## Strategy

Use a scripted local GDB session with the bundled loader to record chunk
addresses and allocator metadata across the exact large-bin and tcache
sequences. Convert those observations into a corrected exploit plan only if
Approach 01 fails for a specific allocator-state reason.

---

## Steps

1. Read `_SOLVE_LOG.md`, the Approach 01 failed record, and this file.
2. Save all GDB command files and parsers under `artifacts/` before running.
3. Break on `malloc`, `free`, and the return sites in the four menu operations.
4. Record requested sizes, returned pointers, freed chunk headers, bin links,
   tcache counts, and the arena pointer disclosed by stale Inspect.
5. Confirm whether the target tcache entry stores a raw or encoded forward
   pointer.
6. Derive a corrected allocator sequence and exact libc-base delta from the
   supplied build.
7. Implement and independently verify only that corrected sequence.
8. Update all required documentation and stop.

---

## Expected Output

A trace-backed allocation/free sequence and exact leak interpretation that
removes the specific allocator blocker recorded by Approach 01, ideally
culminating in a locally and remotely verified exploit.

---

## Abort Criteria

- Approach 01 has not been attempted and marked failed.
- The trace disproves controllable UAF read/write or reveals no viable target.
- Local behavior cannot be reproduced with the supplied loader/libc.
- Context window is running low without a concrete corrected sequence.
