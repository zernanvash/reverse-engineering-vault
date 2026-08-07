# Approach 01 — UAF Unsorted Leak and Tcache Hook Overwrite

**Slug**: uaf_unsorted_tcache_hook  
**Status**: SOLVED  
**Confidence**: HIGH  
**Estimated Time**: 30 min  
**Tier**: 2  
**Tools**: Python, pwntools, bundled glibc, GDB, GhidraMCP

---

## Evidence Basis

- `destroy_relic` disassembly at `0x164a..0x167c`: calls
  `free(slot->data)` and clears only `slot->active`.
- `inspect_relic` disassembly at `0x1552..0x158a`: passes the stored pointer and
  stored signed size directly to `write(1, ...)`, with no active check.
- `inscribe_relic` disassembly at `0x1448..0x1480`: passes the stored pointer and
  size directly to `read(0, ...)`, with no active check.
- `forge_relic` disassembly at `0x127e..0x1358`: permits index 0..63 and any
  non-negative size, stores the result of `malloc`, and marks the slot active.
- Bundled `libc.so.6` string identifies Ubuntu glibc
  `2.31-0ubuntu9.17`; this version exposes `__free_hook` and predates glibc
  safe-linking.
- Full RELRO prevents a GOT overwrite, making a libc hook a suitable write
  target once libc is disclosed.
- GhidraMCP decompiled the four operations at rebased addresses `0x10121c`,
  `0x10139d`, `0x1014ba`, and `0x1015b0`, independently confirming the missing
  active checks and retained pointer/size.
- GhidraMCP XREFs to `0x104040`, `0x104048`, and `0x10404c` confirm the pointer,
  size, and active fields used by those functions.

---

## Strategy

Turn the stale slot into two allocator primitives. First allocate a large chunk
plus a guard chunk, free the large chunk, and inspect its stale entry to leak an
unsorted-bin arena pointer; calculate the supplied libc base from a locally
confirmed delta. Then allocate and free a tcache-sized chunk, use the stale edit
operation to replace its `fd` with the runtime address of `__free_hook`, and
perform two same-size allocations so the second allocation overlaps the hook.
Write the runtime address of `system` there, allocate a chunk containing
`/bin/sh\x00`, and destroy it to trigger `system("/bin/sh")`.

## Implementation Route

agy received the complete scoped handoff. Its first run could not bind a local
language-server socket inside the sandbox; the approved unsandboxed retry
refused exploit implementation and produced no usable artifact. The documented
BUILD fallback is therefore being used to implement this same approach
directly.

---

## Steps

1. Read `_SOLVE_LOG.md` and this file in full. Confirm no failed approach file
   has appeared since PLAN.
2. Prefer the required agy handoff. Include all addresses, the 16-byte slot
   layout, glibc version, exact UAF topology, files to create, local/remote
   verification requirements, and the prohibition on modifying the challenge
   source directory.
3. Save the implementation first as
   `artifacts/solver_01_uaf_unsorted_tcache_hook.py`.
4. Implement robust menu helpers for Forge, Inscribe, Inspect, and Destroy.
   Use the exact supplied loader/libc for local launch.
5. Allocate an unsorted-bin-sized chunk (candidate user size `0x500`) and a
   non-adjacent guard chunk. Free the large chunk and inspect the stale slot.
6. Parse the first leaked arena pointer. Independently establish its
   `main_arena`/libc delta against the bundled libc under GDB; do not copy an
   offset from an unrelated libc build.
7. Resolve `system` and `__free_hook` from the bundled libc at runtime.
8. Allocate a tcache-sized chunk, free it, and inscribe the stale entry so its
   forward pointer becomes `__free_hook`. Confirm glibc 2.31 accepts the raw
   pointer (no safe-link encoding).
9. Allocate twice from that size class. Inscribe the hook-overlapping result
   with `p64(system)`.
10. Forge and inscribe a separate active chunk with `/bin/sh\x00`, then destroy
    it to call `system`.
11. Verify locally by executing a deterministic command such as
    `echo CORRODED_CROWN_PWNED`; do not accept an unexplained interactive hang.
12. Only after local verification, connect to `154.57.164.71:31921`, repeat the
    exploit, obtain the flag, and verify its exact returned format.
13. Read every created/modified file, rerun the solver independently, then
    update `_SOLVE_LOG.md`, this approach file, and `_TARGET_NOTE.md`.

---

## Expected Output

A locally verified shell under the bundled glibc followed by a remote shell and
the exact challenge flag returned by the service. The flag format is unknown
until observed; do not assume or synthesize it.

---

## Abort Criteria

- The stale show does not return allocator metadata after a guarded large-chunk
  free.
- The supplied libc does not contain a usable `__free_hook`/`system` path.
- The tcache forward pointer is encoded or allocator checks reject the poisoned
  list and no evidence-backed correction is available.
- Local and remote allocator behavior materially differ.
- Context window is running low before a locally reproducible exploit exists.

If aborted, write
`approaches/approach_01_uaf_unsorted_tcache_hook_FAILED.md`, update the solve log,
and stop without starting Approach 02.

---

## Verified Result

- Artifact:
  `artifacts/solver_01_uaf_unsorted_tcache_hook.py`
- Solver SHA256:
  `96ff2e0dcb35939dbcac70c49993bbd8f759ac26ee9c130c608dacbca0793a2e`
- Exact unsorted-bin `fd` delta: `0x1ecbe0`
- Bundled libc offsets:
  `system=0x52290`, `__free_hook=0x1eee48`
- Poison target: `__free_hook - 8`, which is 16-byte aligned
- Local verification: `CORRODED_CROWN_PWNED`
- Remote verification: two fresh connections returned the identical flag
  `HTB{th3_cr0wn_h45_b33n_p01s0n3d_638e7f7fe275d3a76a55d2c461ea5099}`
