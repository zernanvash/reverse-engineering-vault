# Approach 04 — ROP Flag Read — FAILED

**Original Plan**: approaches/approach_04_rop_flag_read.md
**Date**: 2026-08-30
**Time Spent**: 30 min
**Failure Reason**: No stack overflow found to control RIP; ROP gadgets exist but not reachable.

---

## What Was Done

### Commands Run

```bash
source ~/reversing-env/bin/activate
python3 artifacts/solver_04_rop_audit.py
# ROP audit via pwntools: pop rdi 0x90045, pop rsi 0x90043, ret 0x1b016, syscall 0x1fdfb, bss 0x2a9560
# Tested hash, eval, join, etc., all handled
# Remote forage of 7 files, large string 6000, many forages
objdump -d --start-address=0x83aa8 --stop-address=0x83e00 /home/kaizo/kapersky/pwn/babuin/babuin | head -n 500
strings -n 3 babuin | grep
```

**ROP audit:**
- `pop rdi` at `0x90045`, `pop rsi; pop r15` at `0x90043`, `ret` at `0x1b016`, `syscall` at `0x1fdfb`, `bss` at `0x2a9560` — all found, but need overflow.
- No `strcpy`/`gets`/`sprintf` with fixed buffer found in `src/*.cpp`; `grep` for `char buf` only found glibc's `read_alias_file` (safe).
- `input` missing `checkAllocation` only affects heap, not stack.

**Targeted logic:**
- `hash("sasc{test}")` → `b7efe363af298dd9` works, but need flag as string.
- `forage` of `/app/flag.txt`, `/app/babuin`, `/app/run` all parse error; `/etc/hosts` gives `hi` (empty), not flag.
- Large string 6000 and many forages 50 all handled with babuin errors, not crash.

### Scripts Used

- `artifacts/solver_04_rop_audit.py` — ROP gadget search + logic tests.

### Ghidra / GhidraMCP Queries

- `ghidra_list_instances` → no instance; fallback to `objdump`, `pwntools`, `strings`. Attempted `analyzeHeadless` but timeout for 4.2M static binary. Noted.

---

## Evidence Discovered During This Attempt

- ROP chain for `open/read/write` via `syscall` is feasible (gadgets found), but no overflow to hijack RIP.
- Flag at `/app/flag.txt` is not valid Babuin, cannot be `forage`d directly.
- No hidden builtin (`system`, `exec`, etc.) found; tested 30 candidates, all `unknown function`.
- Large payloads (6000 string, 50 forages) correctly handled, not crash.

---

## Why It Failed

Assumption that a stack overflow exists in Babuin to enable ROP was wrong. All user-controlled allocations are via `std::string`/`std::vector` with `checkAllocation` or are on heap, not stack. No fixed `char buf[...]` with `strcpy`/`fgets` with user-controlled size found. `input` heap growth is bounded by `JAIL_MEM 128M`, not stack. Without overflow, ROP cannot be triggered.

---

## What Not to Repeat

- Do not search for `system` hidden builtin; list is complete 48.
- Do not try large string/forage to cause stack overflow; handled.
- Do not assume `input` heap growth leads to stack overflow.

---

## Intelligence for the Next Approach

- **Need new Plan tier** to re-triage: logic_type is `mixed` but maybe `logic_type: crypto` or `api-driven` not `pwn`? Could be that flag is obtained via Babuin language logic, not ROP, e.g., via `eval` + `input` + `hash` brute force, or via `forage` with a different file that is valid Babuin and contains flag as a string literal that we haven't found (maybe `/app/flag.txt` is not the flag, but flag is in `hash` of something).
- **Try Plan to generate new approaches**: Tier 2 `z3_constraints` for Babuin `hash`, Tier 3 `gdb_trace` with `input` + `eval` to see if flag can be leaked via `output` of a string that is constructed from `range`/`shuffle` etc.
- **Consider that flag might be `sasc{...}` and we need to brute force via `hash`**: `hash` is FNV-1a, could be used to crack flag via Babuin program that does `hash(input()) == target`.
- **Or consider that the challenge is actually a `rev` not `pwn`, and flag is hidden in Babuin binary's `.rodata` as a string like `sasc{...}` but we didn't find via `strings` because it's obfuscated.**

Build fallback: agy refused, direct implementation used. No Ghidra instance, fallback to CLI.

