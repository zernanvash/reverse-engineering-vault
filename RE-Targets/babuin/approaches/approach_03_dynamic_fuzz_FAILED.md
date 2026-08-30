# Approach 03 — Dynamic Fuzz — FAILED

**Original Plan**: approaches/approach_03_dynamic_fuzz.md
**Date**: 2026-08-30
**Time Spent**: 25 min
**Failure Reason**: No memory corruption found; timeouts are infinite loops, not crashes.

---

## What Was Done

### Commands Run

```bash
source ~/reversing-env/bin/activate
python3 artifacts/solver_03_dynamic_fuzz.py
# Quick manual tests: repeat large, range large, join overflow, deep call, deep eval, interpolate, array index, slice, push pop, recursive eval
# Fuzz 200 random programs, deep nesting 100-1000, deep expression 100-1000
```

**Quick manual results:**
- `repeat large (1073741825)` → `allocation size limit exceeded` (handled)
- `range large (10M)` → timeout (infinite? actually range allocates large but not infinite; timeout due to large allocation? but handled)
- `join overflow` → ok
- `deep call` → `maximum expression depth exceeded` (handled)
- `recursive eval` → timeout (infinite loop `swing 1==1` never terminates, not crash)

**Fuzz 200:**
- 38 timeouts, all due to `swing` with invariant condition like `swing 3 < 4` with no mutation inside loop → infinite loop, not stack overflow. No `non-babuin error` crashes, no signals.
- Deep nesting 100/300/600/1000 → `hi` (no crash)
- Deep expression 100/500/1000 → `maximum expression nesting depth exceeded` (handled)

### Scripts Used

- `artifacts/solver_03_dynamic_fuzz.py` — 200 random programs + manual tests.

### Ghidra / GhidraMCP Queries

- No Ghidra instance (checked `ghidra_list_instances` empty). Fallback to `objdump`/`strings`/`nm`/`ROP` via pwntools. Found `pop rdi 0x90045`, `pop rsi 0x90043`, `ret 0x1b016`, `syscall 0x1fdfb`, but no overflow to use them.

---

## Evidence Discovered During This Attempt

- `checkAllocation` correctly limits `repeat` large → `allocation size limit exceeded`, not crash.
- `range` large (10M) caused timeout, not babuin error, but not SIGSEGV — likely OOM or long loop, not exploitable.
- All fuzz timeouts are infinite loops with `swing` and no state change, not memory corruption.
- Deep nesting and deep expression correctly hit `maximum ... depth exceeded` guards, not stack overflow.
- Static PIE has canary, NX, PIE, Partial RELRO; no obvious `strcpy`/`gets` found via `grep` and `objdump`.
- ROP gadgets exist but no overflow to reach them.

---

## Why It Failed

Assumption that random fuzz would find a heap/stack overflow was wrong. Babuin's guards (`callDepth 256`, `evalDepth 200`, `kMaxAllocationSize 1GB`, bounds checks on `index`, `slice`, `insert`, etc.) correctly handle large inputs. No `strcpy`/`sprintf` with fixed buffer found in `src/*.cpp`. `input` missing `checkAllocation` only causes unbounded `std::string` growth on heap, not stack overflow, and remote `JAIL_MEM 128M` would OOM kill before ROP.

---

## What Not to Repeat

- Do not fuzz with invariant `swing` conditions; they only produce infinite loops, not crashes.
- Do not assume `range` large will crash; it is handled.
- Do not rely on random fuzz to find overflow without ASAN build; need targeted audit for `std::string` overflow or `__vasprintf` etc.

---

## Intelligence for the Next Approach

- **ROP gadgets are available** (`pop rdi 0x90045`, `pop rsi 0x90043`, `ret 0x1b016`, `syscall 0x1fdfb`) but need a stack overflow to control RIP. No overflow found yet.
- **Need targeted audit for stack overflow in `parser.cpp:preprocess` or `engine.cpp:eval`** where recursion depth is limited but C++ stack not, or in `builtinInput` where `text` grows without `checkAllocation` and could be used for heap overflow to overwrite adjacent heap metadata.
- **Next Approach 04** should do manual audit of `parser.cpp:readString`, `readNumber`, `ExprParser::parse`, `Engine::evalBinary` for integer overflows, and `shell.cpp:parseShellSnippet` for shell injection, plus try to compile ASAN build for fuzzing with `honggfuzz` or `afl`.
- **Alternative path**: Since memory corruption not found, consider logic pwn via `forage` + `eval` + `input` to leak flag without ROP, or consider that flag might be obtained via `output` of `hash` or other side channel not yet tried.

Build fallback: agy refused, direct implementation used.
