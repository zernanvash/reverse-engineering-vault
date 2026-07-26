# SOLVE LOG — goingtoofaraway5

**Binary**: `/home/kaizo/challenges/rev/junior_crypt/goingtoofaraway5.exe`
**SHA256**: 4250d40739aab526e7b7745820cfc90509135cdb09c868491b0fe53c359d5ac6
**Status**: SOLVED
**Flag**: `This_is_totally_flag`
**Last Updated**: 2026-07-22

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | static_analysis_decoys | SOLVED | approaches/approach_01_static_analysis_decoys.md |

---

## Handoff Notes

Approach 01 solved: the 5th (1-indexed) pushed string address "This_is_totally_flag" is the intended flag. Challenge name "goingtoofaraway5" hints the 5th item is the real one. The string literally says "this IS totally flag" — the only one among 101 decoys claiming to be the real flag.

---

## Evidence Summary

- <2026-07-22>: PE32 output-only binary (GetStdHandle/WriteFile/ExitProcess imports)
- <2026-07-22>: 101 fake flag strings in .data, all decoys
- <2026-07-22>: Heavy obfuscation with NOP padding and junk CMP/JZ/JNZ creating infinite loops
- <2026-07-22>: Success block at 0x401169 pushes 5 string addresses then exits
- <2026-07-22>: Patch required to reach success block (3 instruction patches)
- <2026-07-22>: Emulated patched binary — prints strings from 5 positions, exits
- <2026-07-22>: 5th pushed string (0x40304c) = "This_is_totally_flag" — truthful among decoys
- <2026-07-22>: Challenge name "goingtoofaraway5" = go past decoys to the 5th one
