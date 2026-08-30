# Approach 01 — Reverse WASM Cipher and Solver

**Slug**: reverse_wasm
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, WASM decompiler, Node.js / Python emulation / Z3

---

## Evidence Basis

- `safe.html` instantiates WASM with `{ env: { e: (c => eval(wgs(c))), memory }}`.
- Function `f_j` performs check:
  1. `env_e(67504)` is called.
  2. 36-byte target array at 67536 is copied and decrypted via `f_d()`.
  3. 187-byte payload at 67312 is copied and decrypted via `f_h()`, then `env_e()` evaluates it to get key/param `b[72]`.
  4. Flag length checked == 36.
  5. `f_c(flag, 36, b[72], 32, out_buf)` derives/transforms flag into 32/36-byte output.
  6. `f_k(out_buf, target_array, 36) == 0` verifies flag.

---

## Strategy

1. Analyze `f_d()`, `f_h()`, and JS eval strings to extract exact target bytes and key `b[72]`.
2. Analyze `f_c()` algorithm (PBKDF2/Argon2/AES/RC4/custom).
3. If `f_c` is invertible or modelable in Python/Z3, solve for flag.
4. Verify flag using `check_flag` in Node.js / WASM environment.

---

## Steps

1. Extract strings at 67504 and 67312 and trace `f_d()` and `f_h()`.
2. Emulate or execute the JS eval payload using Node.js to get `b[72]`.
3. Analyze `f_c()` pseudocode.
4. Implement solver in Python and obtain flag.
5. Verify flag against WASM binary.

---

## Expected Output

Flag string of length 36 matching `check_flag` check.

---

## Abort Criteria

- `f_c()` is a cryptographically secure one-way hash (e.g. SHA-256) where input space cannot be inverted or bruteforce-searched.
