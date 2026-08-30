# SOLVE LOG — awasmsafe

**Binary**: /home/kaizo/kapersky/rev/awasmsafe/awasmsafe_b70b40963c94d668.AppImage
**SHA256**: 4a49511e879365854c303db6f9f144a1562113f4c7380ac25a2d4fe99742f749
**Status**: SOLVED
**Flag**: kaspersky{w4sm_3lectrif1ed_7d19ae15}
**Last Updated**: 2026-08-29

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | reverse_wasm | SOLVED | approaches/approach_01_reverse_wasm.md |

---

## Handoff Notes

- Challenge solved successfully via static & dynamic WASM/JS reversal.
- WASM binary extracted from gzip blob in Electron app's `safe.html`.
- Decrypted WASM LCG tables and Chromium V8 environment fingerprinting expressions.
- Extracted 32-byte RC4 key using `h(script_text, sha256_b64)`.
- Decrypted 36-byte target array using RC4 to recover flag `kaspersky{w4sm_3lectrif1ed_7d19ae15}`.

---

## Evidence Summary

- 2026-08-29: Extracted `challenge.wasm` from gzip blob in Electron `safe.html`.
- 2026-08-29: Decompiled WASM. Target length is 36 bytes.
- 2026-08-29: Reconstructed WASM LCG PRNG (`f_d`), key modification (`f_e`), decryption (`f_h`), and RC4 algorithm (`f_c`).
- 2026-08-29: Solved RC4 keystream and recovered flag `kaspersky{w4sm_3lectrif1ed_7d19ae15}`.
