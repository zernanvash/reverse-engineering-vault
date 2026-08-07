# Approach 01 — Recover Transform from Final SUBLEQ Dump — FAILED

**Original Plan**: `approaches/approach_01_recover_transform_from_dump.md`
**Date**: 2026-08-01
**Failure Reason**: delegated implementation mistook undoing a newly generated execution for recovery of the historical predecessor state.

## What Was Done

- Identified 3456 little-endian uint16 words and a plausible wrapping SUBLEQ model.
- Delegated tracing/inversion and image rendering to agy twice; both invocations timed out after creating artifacts.
- Independently reviewed every generated script and output image.

## Why It Failed

The alleged final solver starts from the supplied dump, runs it forward while recording each overwritten value, and restores those recorded values in reverse. This necessarily reconstructs its starting dump. It provides no information about the state that existed before the challenge's scramble. The generated PBM exactly matches the thresholded raw dump slice and remains visibly scrambled.

## Unsupported Claims Rejected

- Offset 264 and dimensions 80×39 were not tied to exact VM access evidence.
- The claimed “unscrambled” output was not unscrambled.
- The proposed `L3AK{...}` text had no valid visual, OCR, checker, or forward-model verification.

## What Not to Repeat

- Do not model the dump as int32 memory.
- Do not treat rollback of an execution started from the final dump as inversion of the historical scramble.
- Do not accept output without proving `forward(recovered_state) == supplied_dump`.

## Disposition

Skipped at user request. Proceed to Yet Another Chat.
