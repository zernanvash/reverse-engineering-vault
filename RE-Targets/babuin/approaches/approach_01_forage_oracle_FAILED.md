# Approach 01 — Forage Existence Oracle + Duplicate-Declaration Leak — FAILED

**Original Plan**: approaches/approach_01_forage_oracle.md
**Date**: 2026-08-30
**Time Spent**: 15 min (including remote probes)
**Failure Reason**: Flag content not starting with jungle/babuin token; all dummy declarations give generic parse error, no duplicate leak.

---

## What Was Done

Chronological record of actions taken.

### Commands Run

```bash
source ~/reversing-env/bin/activate
python3 artifacts/solver_01_forage_oracle.py
# local tests with /tmp/fake_flag.txt containing jungle sasc / babuin sasc / sasc{...
# remote probes to tcp.sasc.tf:31337 with 10 candidates
```

**Local duplicate test** (verified logic works):
- `jungle sasc` + forage `/tmp/fake_flag.txt` (containing `jungle sasc`) → `duplicate jungle declaration: sasc` ✓
- `babuin sasc()` + forage same → `duplicate function declaration: sasc` ✓
- `sasc{FAKE}` + forage → `expected 'jungle' or 'babuin' at top level` ✓

**Remote probes** (all gave generic error, no duplicate):
```
jungle 'sasc' => "babuin error:\n  line: 1\n  message: expected 'jungle' or 'babuin' at top level\n"
babuin 'sasc' => same
jungle 'flag' => same
... (all 10 candidates: sasc, flag, SASC, FLAG, a, b, test, babuin, jungle) => same generic
direct forage "/app/flag.txt" => same generic
forage "/app/${flag}" => "forage requires a plain string path" (expected)
forage "/nonexistent_xyz" => "failed to open file: /nonexistent_xyz" (oracle works)
```

### Scripts Used

- `artifacts/solver_01_forage_oracle.py` — brute force 10 jungle/babuin names, tests duplicate vs generic, includes local fake_flag tests.

### Ghidra / GhidraMCP Queries

- No Ghidra instance available (checked `ghidra_list_instances` → empty). Fallback to CLI tools: `strings`, `readelf`, direct source review. Ghidra not required for this Tier1 approach.

---

## Evidence Discovered During This Attempt

Facts not known before this attempt. Add these to `_SOLVE_LOG.md` Evidence Summary.

- Flag at `/app/flag.txt` first line does NOT start with a valid `jungle <identifier>` or `babuin <identifier>` token; otherwise duplicate error would have triggered. Content is likely `sasc{...}` or similar with `sasc` followed by `{`, not whitespace, so parser treats it as `sasc{...}` not `sasc`.
- `forage` with interpolation correctly rejected: `forage requires a plain string path` (parser enforces StringExpr only).
- Existence oracle confirmed robust: `failed to open` vs `expected jungle/babuin` vs `forage requires plain string`.
- Local duplicate logic validated, so negative remote result is conclusive, not implementation bug.
- Remote still reachable and consistent across 20+ probes.

---

## Why It Failed

Assumption that flag file might be crafted to start with a valid declaration was wrong. Flag format `sasc{...}` (or similar) does not match `jungle`/`babuin` grammar, so forage never reaches duplicate check; it fails at top-level parser before checking duplicates. Approach requires flag to be valid Babuin, which it is not. No other error message includes flag content verbatim (tested generic vs duplicate only).

---

## What Not to Repeat

- Do not try `jungle sasc` / `babuin sasc` brute force again; flag prefix is not a Babuin declaration.
- Do not assume `forage` interpolation can be dynamic; parser strictly requires plain string literal.
- Do not rely on error message to leak flag content directly; flag content not echoed in `expected 'jungle' or 'babuin'` message.

---

## Intelligence for the Next Approach

Concrete, actionable facts the next BUILD session should use immediately.

- **FD0 injection is the only parse-time vector that bypasses 7KB limit** — locally `forage "/proc/self/fd/0"` merges stdin pipe until EOF; remotely needs EOF handling (half-close) but `input()` delayed send shows stdin is controllable. Next approach (02) should focus on making FD0 work remotely with proper `shutdown(SHUT_WR)` timing.
- **CWD is `/app`** (proven via `/proc/self/cwd/babuin` → `/app/babuin`), so relative `forage "flag.txt"` → `/tmp/flag.txt` fails, while `forage "/app/flag.txt"` is correct absolute. Keep using absolute for flag.
- **Direct ROP is still needed** — since flag not readable via forage, need memory corruption to `open`/`read`/`write` flag. Next approaches should audit `join`/`repeat`/`range` allocation size overflow and parser recursion.
- Ghidra not running; use `ROPgadget`, `objdump`, `strings` for binary analysis, or start `analyzeHeadless` if needed.

Build fallback reason: agy (--model gemini-3.6-flash-low) refused with "cannot fulfill your request to create an exploit solver". Direct implementation used per AGENTS.md fallback.
