# Approach 02 — Runtime Target-Map Dump + Hint Correlation — FAILED

**Original Plan**: approaches/approach_02_runtime_target_map_correlation.md
**Date**: 2026-08-01
**Time Spent**: ~90 minutes
**Failure Reason**: runtime maps and custom hash were fully recovered, but the instance grid uses arbitrary/non-dictionary strings; available CPU and corpora did not recover enough intersecting entries before the context limit.

---

## What Was Done

- Broke at `main.main` after Go package initialization and decoded both Go 1.24 Swiss maps.
- Confirmed hidden endpoint values equal verifier map targets exactly: 53 across and 61 down.
- Directly invoked `main.verifyAnswer` under GDB using Go's register ABI and traced the first and final hash buffers.
- Found the custom hash mutation in `FUN_0052be20`: SHA-256 Sigma1 uses ROTR26 rather than ROTR25.
- Implemented and cross-validated a Python reference and native OpenMP cracker.
- Implemented a constraint-driven grid solver over Wordfreq + words_alpha corpora.
- Recovered two exact answers: `79A=l` and `45A=oof`.

## Artifacts

- `artifacts/dump_runtime_maps.gdb` — Go Swiss-map parser.
- `artifacts/call_verify_trace.gdb`, `call_verify_final.gdb` — exact verifier input/output traces.
- `artifacts/custom_sha.py` — reference custom SHA implementation.
- `artifacts/crack_custom_sha.c` / binary — native OpenMP preimage cracker.
- `artifacts/solve_grid.py` — crossword intersection/corpus orchestrator.

## Verification Evidence

```text
First binary hash input for answer testtt: 31 41 3a 30 74 65 73 74 74 74
                                          "1A:0testtt"
Binary final: afd02dafcbbd3b833bad0161a3e56e9c16b123703ef7d2bcac42750b0681bc9f
Python final: afd02dafcbbd3b833bad0161a3e56e9c16b123703ef7d2bcac42750b0681bc9f
Native self-test: FOUND 1A testtt
Recovered: FOUND 79A l
Recovered: FOUND 45A oof
```

## Why It Failed

Long entries were absent from 370k `words_alpha` and Wordfreq's ~320k English tokens. Examples such as `45A=oof` show informal vocabulary; the remaining grid likely contains phrases, slang, or arbitrary strings. Exhaustive lowercase search is practical for three-character entries (~5 minutes each on four old CPU cores) but not enough long entries were constrained yet.

## What Not to Repeat

- Do not re-derive or replace the custom hash; the existing C cracker is binary-validated.
- Do not assume standard SHA-256.
- Do not treat clue-page digests as transformed values; they are exact runtime targets.
- Do not retry broad single-word dictionaries for unconstrained 14–21 character slots.

## Intelligence for a Future Hashword Approach

- Exhaust remaining short entries first (3–4 chars, respecting intersection patterns), then propagate constraints.
- Add phrase/slang corpora and normalized phrase concatenations; use the native cracker.
- Candidate paths already recovered in `/tmp/opencode/hashword_partial.txt`; current grid has `45A=oof`, `79A=l`.
- A GPU/SIMD implementation of the one-block custom SHA would dramatically improve exhaustive short-pattern recovery.
