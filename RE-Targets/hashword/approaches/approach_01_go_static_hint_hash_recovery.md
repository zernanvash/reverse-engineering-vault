# Approach 01 — Go Static Recovery + Hint Hash Resolution

**Slug**: go_static_hint_hash_recovery
**Status**: FAILED
**Confidence**: HIGH
**Estimated Time**: 30–60 min
**Tier**: 2
**Tools**: GhidraMCP, Python, HTTP, Go pclntab recovery

---

## Evidence Basis

- `/download` is a stripped Go ELF64 with `.gopclntab` and application symbol strings.
- Relevant functions survive by name: `main.verifyAnswer`, `main.deriveFlag`, and source files under `hashword/`.
- Hidden route `/meow-meow-gimme-a-hint` leaks SHA-256-like digests for every across/down clue identifier.
- Binary strings contain a large crossword bitmap and application data.

## Strategy

Recover the Go application functions and puzzle tables from `.gopclntab`/rodata. Determine exactly what is hashed by `verifyAnswer`, resolve each answer from the embedded word corpus or crossword intersections, then reproduce `deriveFlag` and submit/verify against the timed instance.

## Steps

1. Recover addresses for `main.verifyAnswer`, `main.deriveFlag`, puzzle initialization, and HTTP/client paths.
2. Decompile/disassemble those functions in Ghidra and extract hash normalization, puzzle geometry, answer lengths, and flag derivation.
3. Save an evidence-backed solver under `artifacts/`.
4. Resolve the grid and derive the candidate flag offline.
5. Submit to the live instance and independently verify the returned flag.
6. Update `_SOLVE_LOG.md`, this approach, and `_TARGET_NOTE.md`.

## Expected Output

A server-confirmed `L3AK{...}` flag.

## Abort Criteria

- The downloaded binary is instance-specific and expires before tables can be recovered.
- The hash preimages require an unavailable external corpus and no intersection constraints reduce them.
- Static recovery is blocked; then use runtime tracing and ask agy for scoped insights.
