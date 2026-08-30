# Approach 02 — FD0 Parse-Time Injection — FAILED

**Original Plan**: approaches/approach_02_fd0_injection.md
**Date**: 2026-08-30
**Time Spent**: 20 min
**Failure Reason**: Remote `forage "/proc/self/fd/0"` blocks indefinitely; no half-close method yields `hi`.

---

## What Was Done

### Commands Run

```bash
source ~/reversing-env/bin/activate
python3 artifacts/solver_02_fd0_injection.py
# local: forage "/proc/self/fd/0" with injected jungle/babuin → hi success
# remote: 6 variants (delayed no shutdown, delayed + shutdown, together + shutdown, empty, injected function)
```

**Local (pipe) — success:**
- `jungle Test` injected → `hi` RC0
- empty → `hi` RC0
- `babuin injected()` with `output("from_injected")` → `from_injected42` RC0

**Remote (socket) — all empty (no hi, no error, timeout):**
```
Test1 delayed no shutdown → ""
Test2 delayed with shutdown → ""
Test3 together with shutdown → ""
Test4 empty → ""
Test5 injected function → ""
Test6 together → ""
/proc/self/fd/0 => '' (blocks)
/dev/fd/0 => 'failed to open file: /dev/fd/0'
/proc/self/fd/1 => '' (blocks)
```

### Scripts Used

- `artifacts/solver_02_fd0_injection.py` — tests 3 EOF methods + alternative FDs + nested forage.

### Ghidra / GhidraMCP Queries

- `ghidra_list_instances` → no running Ghidra; fallback to CLI + source review. Not needed for this Tier2 test.

---

## Evidence Discovered During This Attempt

- Local fd0 injection via pipe works, but remote socket via `ifstream` + `rdbuf` until EOF never returns, even with `shutdown(SHUT_WR)`. Suggests jail's stdin is not directly socket but pipe where half-close not propagated, or `ifstream` on socket blocks awaiting more data than we provide (maybe reads in larger chunks and waits for timeout).
- Alternative FDs: `/dev/fd/0` fails to open, `/proc/self/fd/1` also blocks (stdout is socket, reading from it blocks).
- No viable parse-time injection remotely without EOF. Limits 7KB bypass not achievable via this vector.
- Remote still reachable for normal programs (non-fd0) — confirmed.

---

## Why It Failed

Assumption that `ifstream` on `/proc/self/fd/0` would see EOF after `shutdown(SHUT_WR)` was wrong. Babuin's `readSourceFile` does `ss << in.rdbuf()` which for socket/pipe will block until EOF, but jail's forwarding (likely `socat` or `pwn.red` wrapper) does not propagate half-close to child, so child never sees EOF and hangs until JAIL_TIME timeout (180s). Our recv timeout 3s gives empty.

---

## What Not to Repeat

- Do not try `forage "/proc/self/fd/0"` with any EOF method; all block.
- Do not assume pipe vs socket equivalence; local success does not guarantee remote.
- Do not use `/dev/fd/0` — fails to open.

---

## Intelligence for the Next Approach

- **Size limit 7KB is hard** — cannot bypass via fd0 remotely; ROP payload must fit within 7KB (should be fine, ROP chain <1KB).
- **Need to focus on memory corruption within 7KB payload**, not injection.
- **Use direct `babuin` program with `input`/`output` for interactive ROP**, not forage.
- **Next: Approach 03 dynamic fuzz** with GDB to find crash, then Approach 04 ROP. Use `ROPgadget` and `pwntools` for gadget search.

Build fallback: agy refused, direct implementation used.
