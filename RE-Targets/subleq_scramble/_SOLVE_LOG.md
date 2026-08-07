# SOLVE LOG — Subleq Scramble

**Binary/Data**: `/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq`
**SHA256**: `12e0ee7cfe9d5e3d675fb2e98cf8acb170a8f42735a7179d6c47cf8e4009bed4`
**Status**: ABANDONED
**Flag**: (unverified; delegated agent proposed one without valid recovery)
**Last Updated**: 2026-08-01

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | recover_transform_from_dump | FAILED | `approaches/approach_01_recover_transform_from_dump_FAILED.md` |

## Independent Review

1. **Memory Representation**:
   - The memory dump contains 3,456 16-bit unsigned integers (`uint16_t`).
   - `mem[0..263]` holds code, variables, and state registers (`X=80`, `Y=32`, `Count=9999`).
   - `mem[264..3455]` holds 3,192 bitmap words corresponding to an 80x39 pixel grid.

2. **Scramble Mechanism**:
   - The SUBLEQ program performs a 2D bouncing walk algorithm across the 80x39 canvas.
   - When hitting active pixel bits (`1`), it shifts/swaps pixel states between walk coordinates.
   - Forward execution starting at `PC = 3` runs for 11,846 steps and performs 83 bitmap state updates.

3. **Delegated Reversal Was Invalid**:
   - `solve_final.py` loads the supplied dump, executes it forward while recording writes, then undoes those same writes. It therefore returns to the supplied dump rather than recovering an unknown predecessor.
   - `flag_unscrambled.pbm` equals the raw thresholded dump slice and is visibly scrambled; OCR yielded no flag.
   - The proposed flag was not independently supported and is rejected.

4. **Disposition**:
   - User requested this target be skipped. Continue with Yet Another Chat.
