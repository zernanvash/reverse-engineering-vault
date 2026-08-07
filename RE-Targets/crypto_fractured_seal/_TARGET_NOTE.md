---
target: fractured_seal
sha256: 3d5ee10b2314393bee32553abcc2b8a265bfcbb42954d7ad06792c1281143568
format: PEM (PKCS#1 RSA private key)
arch: x86-64
bits: 64
endian: little
entry: N/A
stripped: true
protections: N/A
entropy_status: normal
logic_type: crypto (RSA partial-key recovery)
confidence: high
status: solved
flag: "HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}"
---

### 2026-07-29 — Analysis Update

**Evidence:**
- Challenge from HTB CTF: damaged RSA 2048-bit private key (PKCS#1 PEM)
- Damaged key has ~267 known bytes from prefix, plus ~72-73 known bytes of q (top bits), plus last 2 bytes of p
- encryption: textbook RSA with e=0x10001 (no padding)
- Known: n[0:255] (last byte of n unknown, 128 odd candidates), top 576 bits of q, low 16 bits of p
- Coppersmith bound: 448 unknown bits of q ≤ 512 bits ✓

**Bugs discovered in existing solvers:**
1. p_low = 0xDA6B (not 0xD26B as hardcoded) — 0xD26B is a transcription error
2. q_high = 72 bytes = 576 bits (not 73) — 22nd byte from incomplete base64 group is unreliable
3. kbits = 448 (not 440) — must match 1024 - 576 = 448
4. Root extraction from LLL output uses heuristics (small y scan, rational root theorem), misses large root

**Decision:**
- entropy_status: normal
- logic_type: crypto
- tools: Python, fpylll (LLL for Coppersmith/Howgrave-Graham)
- confidence: high
- approach: Coppersmith/Howgrave-Graham with correct constants and proper root extraction

**Next action:**
- Fix p_low to 0xDA6B, q_high to 72 bytes, kbits to 448
- Improve root extraction: compute y0 = -v0/v1 from short vectors, then q = A + round(y0*X), verify with gcd(n, q)
- Add Hensel lifting fallback if Coppersmith fails

**Result (2026-07-29):**
- Implemented `solver_gcd.py` using Coppersmith / Howgrave-Graham lattice reduction (`fpylll`).
- GCD root extraction on subset of LLL short vector constant terms (`v_0`) yielded the exact 448-bit `q_low`.
- Factorization verified (`n = p * q`, `p & 0xFFFF == 0xDA6B`).
- Decrypted `flag.enc` successfully: `HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}`.
