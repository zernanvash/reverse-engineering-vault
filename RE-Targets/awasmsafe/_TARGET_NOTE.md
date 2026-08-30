---
target: awasmsafe
sha256: 4a49511e879365854c303db6f9f144a1562113f4c7380ac25a2d4fe99742f749
format: AppImage / Electron (ELF64 AppImage & PE32 Windows EXE)
arch: x86-64 / WebAssembly
bits: 64
endian: little
entry: 0x0
stripped: true
protections:
  pie: true
  nx: true
  canary: true
  relro: full
entropy_status: normal
logic_type: crypto
confidence: high
status: solved
flag: "kaspersky{w4sm_3lectrif1ed_7d19ae15}"
---

## Analysis Log

### 2026-08-29 — Initial Triage & Extraction

Evidence:
- Extracted `awasmsafe_b70b40963c94d668.AppImage` using `--appimage-extract`.
- Unpacked `resources/app.asar` using `asar`.
- `index.js` loads `safe.html`.
- `safe.html` embeds a gzip-compressed WebAssembly module in `window.codeBuffer`.
- Extracted `challenge.wasm` (12995 bytes).
- Decompiled WASM using `wasm-decompile` and `wasm2wat`.
- `check_flag` function accepts string pointer, checks length == 36 bytes.
- Calls KDF / cipher `f_c` and compares 36-byte output with target hash/bytes using `f_k` (memcmp).

Decision:
- Target type: WebAssembly binary embedded in Electron AppImage.
- Reconstruct JS dynamic evaluation logic (`env_e`) and WASM cipher logic to extract/solve flag.

### 2026-08-29 — WASM & JS Reversal and Solve

Evidence:
- WASM module exports `check_flag`, `malloc`, `free`.
- `start` function runs `f_b` -> `f_f`, initializing LCG PRNG tables and decrypting embedded JS strings.
- 54 environment fingerprinting expressions (e.g. `AudioContext.toString().replaceAll(/\n| /g,'').length`) are evaluated via `env_e` import to generate an 8-byte key buffer (`key8`).
- Target 36-byte array at offset 67536 is XOR'd with `key8` and secondary LCG stream `f_d()`.
- Decrypted 187-byte JS payload calls `window.h(script_text, sha256_b64)` to derive a 32-byte key (`key32`).
- WASM function `f_c` implements the RC4 stream cipher using `key32`.
- Decrypted 36-byte target array using RC4 to obtain flag: `kaspersky{w4sm_3lectrif1ed_7d19ae15}`.

Next action:
- Completed.
