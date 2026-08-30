# Approach 01 — Forage Existence Oracle + Duplicate-Declaration Leak

**Slug**: forage_oracle
**Status**: PENDING
**Confidence**: LOW
**Estimated Time**: 5 min
**Tier**: 1
**Tools**: Python, base64, nc, babuin

---

## Evidence Basis

- `src/parser.cpp:932` top-level must be `jungle` or `babuin`, error `expected 'jungle' or 'babuin' at top level` (remote probe confirms for /app/flag.txt).
- `src/parser.cpp:parseProgramFileImpl` `failed to open file: /...` vs parse error distinguishes existence.
- `src/engine.cpp:mergePrograms` duplicate errors include name: `duplicate jungle declaration: <name>`, `duplicate function declaration: <name>`.
- Remote probes: `/app/flag.txt` parse error, `/flag.txt` failed open, `/tmp/flag.txt` failed, `/proc/self/cwd/flag.txt` parse error (CWD /app).
- No other file read primitive at runtime.

---

## Strategy

Try to leak flag via error-message oracle: declare a jungle/function whose name is prefix of flag, then forage flag file; if flag file's first token equals declared name, duplicate error will differ from generic parse error. Also test if flag content can be made to be treated as comment via `//` prefix by injecting dummy comment line via fd0? But Approach 01 scope is only direct forage.

---

## Steps

1. Probe flag prefix via forage + dummy declarations: for each candidate `jungle <candidate>` try `forage "/app/flag.txt"` with `jungle <candidate>` defined before forage, see if error changes from generic to duplicate.
2. Test function duplicate similarly with `babuin <candidate>()`.
3. Test `forage` with string interpolation attempt (should fail `forage requires a plain string path`).
4. Document all error responses for 10 candidates.
5. If any candidate triggers duplicate, brute force flag char by char.

---

## Expected Output

If flag starts with `jungle` or `babuin` token, duplicate error leaks flag. Otherwise generic error → FAILED.

---

## Abort Criteria

- All 10 probes give same generic `expected 'jungle' or 'babuin'` → this approach cannot leak flag.
- Context window low without progress.
