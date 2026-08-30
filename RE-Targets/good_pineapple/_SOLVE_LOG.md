# SOLVE LOG — good_pineapple

**Binary / Media**: `/home/kaizo/kapersky/miscs/challenge_a0aded5e47f5d0b2.mkv`
**Type**: Video Steganography / SIRDS Autostereogram / Flash Subliminal Encoding
**Status**: SOLVED
**Flag**: `kaspersky{g3t_h1dd3n_b4d_4ppl3d_676767}`
**Last Updated**: 2026-08-30

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | sirds_autostereogram_solve | SOLVED | approaches/approach_01_sirds_autostereogram_solve.md |

---

## Evidence Summary

- Decoded the 6572-frame SIRDS stereogram video to a clean 30fps binary animation (Bad Apple parody with Pineapple).
- Identified single-frame subliminal flash glyphs injected at regular temporal intervals of approx 145.35 frames (~4.84s).
- Font used by the author matched as `Ubuntu-Bold`.
- Recovered full character sequence from frame 526 to frame 6046:
  - `kaspersky{`
  - `g3t_h1dd3n_` ("get hidden")
  - `b4d_4ppl3d_` ("bad appled", using letter `l`)
  - `676767`
  - `}`
- Flag confirmed: `kaspersky{g3t_h1dd3n_b4d_4ppl3d_676767}`
