# Approach 01 — Coppersmith Partial q Recovery

**Slug**: coppersmith_partial_q
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 30 min
**Tier**: 2
**Tools**: Python, fpylll

---

## Evidence Basis

- Damaged PEM reveals ~267 bytes of known DER prefix: SEQUENCE header (4), version (3), n header+pad (5), n value bytes 0-254 (255).
- Last byte n[255] at DER offset 267 is unknown (8 bits, 128 odd candidates to brute-force).
- Tail fragment "2msCgYEAwLGx" at end of line 13 decodes to: da 6b 02 81 81 00 c0 b1 b1
  - da 6b = last 2 bytes of p → p_low = 0xDA6B
  - 02 81 81 00 = INTEGER header with leading zero for q (129-byte value, 1024-bit prime)
  - c0 b1 b1 = first 3 bytes of q value
- Line 14 (fully known, 48 bytes) gives q value bytes 4-51.
- Line 15 first 28 chars (7 full base64 groups = 21 bytes) gives q value bytes 52-72.
- Total known q prefix: 3 + 48 + 21 = 72 bytes = 576 bits.
- Unknown low bits of q: 1024 - 576 = 448 bits.
- Coppersmith bound requires kbits ≤ 512. With 448 unknown bits: ✓ PASS.
- encrypt.py uses textbook RSA: m^e mod n → flag.enc.

---

## Strategy

Use Coppersmith/Howgrave-Graham lattice to recover the unknown low 448 bits of q, given known high 576 bits of q and full n (last byte brute-forced). Verify candidate q by checking q divides n, then verify p against known p_low (0xDA6B).

---

## Steps

1. **Build Coppersmith lattice** with f(x) = A + x where A = q_high << 448, looking for root x = q_low < 2^448.
2. **Use parameters**: m=4, t=ceil(m*(1/β-1)) = 4 (for β=0.5), lattice dimension = m + t + 1 = 9.
3. **Run LLL** via fpylll.
4. **Extract root** from each short vector properly:
   - Reconstruct polynomial h(y) = Σ v_j y^j from LLL row coefficients
   - Compute y0 = -v0/v1 (first-order approximation of root)
   - x0 = round(y0 * X) where X = 2^448
   - Try x0 and x0 ± 1, x0 ± 2, ... up to small range
   - Check if gcd(n, A + x0) > 1
5. **For each valid n[255] candidate**:
   - Run Coppersmith
   - Check if q divides n
   - Check p_low = p & 0xFFFF == 0xDA6B
   - Decrypt flag.enc
6. **Fallback**: If Coppersmith fails, use Hensel lifting from p_low and q derived from n * p^(-1) mod 2^16.

---

## Expected Output

- Correct factorization of n into p and q.
- Decrypted plaintext containing flag in format "HTB{...}".

---

## Abort Criteria

- All 128 n[255] candidates fail Coppersmith even with correct parameters
- LLL always fails to produce a short enough vector
- Decryption yields garbage (non-printable, not-flag-like output)
