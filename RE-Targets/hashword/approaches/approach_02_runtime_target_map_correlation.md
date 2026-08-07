# Approach 02 — Runtime Target-Map Dump + Hint Correlation

**Slug**: runtime_target_map_correlation
**Status**: FAILED
**Confidence**: HIGH
**Estimated Time**: 30–60 min
**Tier**: 3
**Tools**: GDB, GhidraMCP, HTTP, Python

---

## Evidence Basis

- Static analysis recovered the exact verifier and grid, but hidden-page digests are not raw verifier targets.
- Across/down verifier targets live in Go maps rooted at `DAT_00744080` and `DAT_00744088` after package initialization.
- `verifyAnswer` is reached at `0x52c2c0`; caller `0x52cb20` passes an entry with number/length/direction.
- The executable is non-PIE (`ET_EXEC`), so GDB addresses are stable.

## Strategy

Dump the initialized Go maps or intercept `verifyAnswer` to recover raw target digests and compare them with the hint-page values. In parallel, enumerate the web service surface and response metadata for the hidden digest generation. Once the transformation is known, resolve answer candidates using the exact crossword intersection graph and verify every answer with raw targets before reproducing `deriveFlag`.

## Steps

1. Identify package init function(s) writing `DAT_00744080/88` and map key/value types.
2. Break after initialization in GDB and dump map headers/buckets or instrument map access in `verifyAnswer`.
3. Correlate raw target values with hidden-page digest values for known clue IDs.
4. Recover the hidden digest transformation or direct answer representation.
5. Build and run a saved solver; verify all 114 entries and complete grid.
6. Reproduce `deriveFlag` or drive the original TUI, verify `L3AK{...}`, and update docs.

## Expected Output

A complete verifier-confirmed grid and `L3AK{...}` flag.

## Abort Criteria

- Runtime map layout cannot be recovered and no caller interception reveals targets.
- Hint values remain cryptographically independent from answers/raw targets after correlation.
- Context window runs low; write a failed record with all runtime evidence.
