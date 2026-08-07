# Approach 04 — Format Oracle — FAILED

**Original Plan**: approaches/approach_04_format_oracle.md
**Date**: 2026-07-29
**Time Spent**: ~4 hours
**Failure Reason**: Format oracle does not provide exploitable structure for key recovery on 2-round AES with 128-bit key.

---

## What Was Done

### Phase 1: Format Oracle Implementation

- Implemented `oracle_attack.py` in `artifacts/` with:
  - Session management (start, collect 15 death saves)
  - Format oracle query function (submit ciphertext, return error type)
  - Key schedule inversion verification (tested against reference crypto.py)
  - Winning state packing function
- Verified oracle behavior against live server `http://154.57.164.71:32425`
  - Known (P, C) pairs load correctly and return full state info
  - Modified ciphertexts reliably fail with appropriate errors
  - Only the original padding block (Encrypt(0x10*16)) works as second block for valid PKCS#7

### Phase 2: Attack Approaches Tested

#### A. Direct Key Verification (infeasible)
- For a guessed key, encrypt winning state, submit to oracle, check for WIN
- 2^128 key space verified computationally infeasible
- Local verification rate: ~1,000-5,000 keys/second
- Total time at this rate: ~10^28 years

#### B. rk2 Partial Brute Force (infeasible)
- Tried to brute-force 4 bytes of rk2 at a time (2^32)
- Key schedule inversion confirmed: ALL 16 bytes of rk2 are needed to compute rk1 and rk0
- Encrypting with partial rk2 produces completely wrong ciphertext regardless of 4 correct bytes
- Confirmatory test: 10 random keys all produce depth-0 errors (LRC fails)

#### C. Oracle-Guided Ciphertext Search (infeasible)
- Tried iterative modification of known ciphertexts, guided by oracle depth
- Avalanche effect verified: changing any byte of ciphertext changes ALL 16 bytes of plaintext
- No exploitable gradient exists in the ciphertext to plaintext mapping
- Probability of randomly finding winning ciphertext: ~2^-94

#### D. Differential Oracle Analysis (negative result)
- Swapped blocks (C0||C0, C1||C0, Random||C0) all fail with padding/length errors
- Only C0||C_padding works (where C_padding = Encrypt(0x10*16))
- Single-byte modifications of known ciphertexts show no exploitable pattern
- All modified ciphertexts fail LRC with overwhelming probability

#### E. Key Schedule Analysis (negative result)
- Inversion formula verified correct: rk2 -> rk1 -> rk0 with 2 SubWord operations
- Key schedule couples ALL 16 bytes -- no subspace reduction possible
- MITM at 128-bit intermediate state: 2^128 on each side, no reduction

#### F. Server Edge Case Testing (negative result)
- `/flag.txt`, `/debug`, `/admin`, `/api/flag`: all 404
- All-zeros ciphertext: "Padding is incorrect"
- Near-winning states (sector=9, x=18, y=13, winning runes, score=0): accepted as death saves
- Random ciphertexts: all fail LRC/padding as expected

---

## Evidence Discovered During This Attempt

- **Padding block consistency**: All 15 death saves in a session share the SAME padding block ciphertext (confirming ECB mode).
- **Cross-pair CT compatibility**: C0_i || C_padding always decrypts to P_i regardless of which death save produced C0_i.
- **Effective oracle behavior**: The oracle reveals the first failing field of the decrypted plaintext. The field order is: PKCS#7 then Length then LRC(byte15) then SIG(byte0) then HP(byte1) then SECTOR(byte2) then X/Y(bytes3-4) then DEATHS(byte13) then RUNE_XOR(bytes8-11) then TRACK(byte12) then FLAGS(byte14).
- **Key schedule inversion**: From rk2 (w8,w9,w10,w11), compute rk1 (w4,w5,w6,w7) and rk0 (w0,w1,w2,w3) using only XOR and 2 SubWord operations. Verified against 5 random keys.
- **No subspace reduction**: All 16 bytes of rk2 affect all 16 bytes of the output through the double IMC-ISR-SB layers.
- **Reasonable oracle query counts**: ~10 queries/second achievable, 256 queries for a byte-level search is feasible per candidate.

---

## Why It Failed

The fundamental reason: **2-round AES with a 128-bit key is computationally resistant to all known attacks with only 16 known plaintexts and a format oracle.**

Specific blockers:
1. **Avalanche effect**: Changing ANY byte of the ciphertext changes ALL 16 bytes of the decrypted plaintext, preventing byte-level oracle exploitation.
2. **No algebraic weakness**: The AES S-box (inversion in GF(2^8)) has algebraic degree 7, giving the 2-round cipher degree 49. With 40 S-box instances, SAT solvers cannot prune the 2^128 key space within practical conflict budgets (confirmed in approaches 01-03).
3. **Insufficient oracle leakage**: The format oracle returns ~1-8 bits of information per query (which field fails first), but this information does not usefully constrain the 128-bit key because the oracle response is dominated by the random avalanche.
4. **No structural shortcut**: The 2-round AES preserves no exploitable linear or differential structure across the full ciphertext length. Column-wise attacks require 256 chosen texts (not 16), and meet-in-the-middle faces a 128-bit barrier on both sides.

---

## What Not to Repeat

- Do not try SAT/Z3 key recovery again -- all three available PySAT backends were benchmarked and none converge.
- Do not try 4-byte rk2 brute force -- key schedule couples all bytes, making partial verification impossible.
- Do not try oracle-guided ciphertext search -- avalanche prevents gradient-based search.
- Do not try column-wise or byte-level algebraic attacks -- 2-round AES achieves full diffusion within 2 rounds.
- Do not assume the challenge has a server-side vulnerability without evidence -- edge case testing found none.

---

## Intelligence for the Next Approach

The challenge likely requires either:
1. A cryptanalytic technique not available in standard tooling (e.g., linear cryptanalysis with 2^43 known plaintexts, impossible differential, or boomerang attack).
2. A vulnerability in the specific SnowCipher construction that differs from standard AES (e.g., column-major ShiftRows might have a weakness when combined with the specific key schedule truncation).
3. A non-cryptographic approach (e.g., timing side-channel, session race condition, or server configuration exploit).

Key facts for any future attempt:
- Remote server: `http://154.57.164.71:32425`
- Cipher: 2-round AES-like SPN with AES S-box, column-major ShiftRows (left rotation), standard MixColumns, AES-128 key schedule truncated to 3 round keys.
- 15 known (P, C) pairs per session.
- Unlimited format oracle queries (load endpoint has no rate limit).
- Padding block is constant (Encrypt(0x10*16)) across all death saves in a session.
- Only C0 || C_padding works as a valid 32-byte ciphertext.
- Key schedule inversion from rk2 is verified correct.
- All approaches exhausted: SAT/Z3, format oracle, brute force, MITM, differential.
