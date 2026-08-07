#!/usr/bin/env python3
"""
Fractured Seal — RSA partial private key recovery.
HTB CTF challenge: damaged PKCS#1 RSA private key, recover flag.

Evidence from PEM:
- n: first 255/256 bytes known (last byte n[255] unknown → brute-force, odd values)
- q: high 576 bits known (from intact tail fragments); low 448 bits unknown
- p: low 16 bits known (0xDA6B from tail)
- e: 0x10001 (from encrypt.py)

Key insight: Knowing 576 high bits of a 1024-bit factor q allows Coppersmith 
(Howgrave-Graham formulation) to recover the full q since 448 < 512 (=n^0.25).
Verified by checking p mod 2^16 == 0xDA6B.

Bound check for m=4: LLL_norm ~ 2^4036 < target ~ 2^4095 ✓
"""

import sys, os, math, base64
from fpylll import IntegerMatrix, LLL

BASE = os.path.dirname(os.path.abspath(__file__))
PEM_PATH = os.path.join(BASE, "crypto_fractured_seal", "fractured_seal.pem")
ENC_PATH = os.path.join(BASE, "crypto_fractured_seal", "flag.enc")

# =======================================================================
# Fragment extraction
# =======================================================================
def extract():
    lines = [l.strip() for l in open(PEM_PATH) if not l.startswith('-----') and l.strip()]

    # --- n (modulus) ---
    # Lines 0-4: fully known = 5×48 = 240 bytes
    # Line 5: first 36 chars known = 27 bytes
    # Total known prefix: 267 bytes
    b64 = ''.join(lines[:5]) + lines[5][:36]
    raw = base64.b64decode(b64)
    # DER: SEQUENCE(4) + version(3) + n_header(4) + n_pad(1) = 12 bytes header
    # n value starts at offset 12, 256 bytes total
    n_bytes = raw[12:12+256]  # Only gets 255 bytes since raw has 267 total
    assert len(n_bytes) == 255, f"Expected 255 bytes of n, got {len(n_bytes)}"
    print(f"[*] n: {len(n_bytes)} known bytes + 1 unknown byte (last)")

    # --- q (partial known high bits) ---
    # Tail at end of line 13 (last 12 chars = 9 bytes DER boundary):
    #   DA 6B | 02 81 81 00 | C0 B1 B1
    #   p_end    q_header     q_value_start
    tail_raw = base64.b64decode('A' * 4 + lines[13][-12:])[-9:]
    assert len(tail_raw) == 9, f"Tail should be 9 bytes, got {len(tail_raw)}"
    p_low = (tail_raw[0] << 8) | tail_raw[1]  # 0xDA6B
    q_start = tail_raw[6:]  # C0 B1 B1 = 3 bytes

    # Line 14: fully known (48 bytes) — continues q value
    line14 = base64.b64decode(lines[14])
    assert len(line14) == 48

    # Line 15: first 28 chars known (7 full Base64 groups = 21 bytes)
    # Using 28 (not 30!) to avoid partial Base64 group alignment errors
    b64_15 = lines[15][:28]
    assert len(b64_15) == 28
    line15 = base64.b64decode(b64_15)  # 28 chars = 21 bytes exactly
    assert len(line15) == 21, f"Line 15 should be 21 bytes, got {len(line15)}"

    # Assemble q_high
    q_high_raw = q_start + line14 + line15
    # q_high = 3 + 48 + 21 = 72 bytes = 576 bits
    assert len(q_high_raw) == 72, f"q_high should be 72 bytes, got {len(q_high_raw)}"
    q_high = int.from_bytes(q_high_raw, 'big')
    q_unknown_bits = 1024 - len(q_high_raw) * 8  # 1024 - 576 = 448
    print(f"[*] q_high: {len(q_high_raw)} bytes = {len(q_high_raw)*8} bits")
    print(f"[*] q_unknown: {q_unknown_bits} bits (threshold: 512 bits)")

    print(f"[*] p_low: 0x{p_low:04x}")
    return n_bytes, q_high, q_unknown_bits, p_low


# =======================================================================
# Coppersmith (Howgrave-Graham) recovery of q's low bits
# Uses shift polynomials f(x)^i * n^(m-i) and f(x)^(m+i)
# =======================================================================
def recover_q(n, q_high, kbits):
    A = q_high << kbits
    X = 1 << kbits
    m = 4  # Sufficient: LLL_norm(2^4036) < target(2^4095)
    t = m  # t = ceil(m*(1/beta-1)) = m for beta=0.5
    dim = m + t + 1  # = 9

    from math import comb
    M = IntegerMatrix(dim, dim)
    row = 0

    # g_i(x) = n^(m-i) * f(x)^i  for i=0..m-1
    for i in range(m):
        nf = n ** (m - i)
        for j in range(i + 1):
            M[row, j] = comb(i, j) * pow(A, i - j) * pow(X, j) * nf
        row += 1

    # g_i(x) = f(x)^i  for i=m..m+t
    for i in range(m, m + t + 1):
        for j in range(i + 1):
            if j < dim:
                M[row, j] = comb(i, j) * pow(A, i - j) * pow(X, j)
        row += 1

    L = LLL.reduction(M)

    # Check all rows for the root
    checked = set()
    for row_idx in range(dim):
        coeffs = tuple(L[row_idx, col] for col in range(dim))
        if coeffs in checked:
            continue
        checked.add(coeffs)

        # Try small y values
        limit = min(20000, X)
        for y0 in range(-limit, limit + 1):
            q_cand = A + y0
            if 1 < q_cand < n and n % q_cand == 0:
                return q_cand

        # Rational root theorem: test divisors of constant term
        const = abs(coeffs[0])
        if 0 < const < 10**8:
            sqrt_c = int(math.isqrt(const))
            for d in range(1, min(sqrt_c + 1, 10000)):
                if const % d == 0:
                    for y0 in (d, -d, const // d, -(const // d)):
                        val = sum(c * pow(y0, j) for j, c in enumerate(coeffs))
                        if val == 0:
                            q_cand = A + y0
                            if 1 < q_cand < n and n % q_cand == 0:
                                return q_cand

        # Try direct gcd with A + delta
        for delta in range(-500, 501):
            g = math.gcd(n, A + delta)
            if 1 < g < n:
                return g

    return None


# =======================================================================
# Main
# =======================================================================
def main():
    n_prefix, q_high, kbits, p_low = extract()
    n_prefix_int = int.from_bytes(n_prefix, 'big')
    ct = open(ENC_PATH, 'rb').read()
    print(f"[*] Ciphertext: {len(ct)} bytes")
    print(f"[*] Brute-forcing n[255] (last byte)...")

    for last_byte in range(1, 256, 2):  # odd only
        n_int = (n_prefix_int << 8) | last_byte

        if n_int % 2 == 0 or n_int.bit_length() != 2048:
            continue
        if any(n_int % sp == 0 for sp in [3, 5, 7, 11, 13, 17, 19, 23]):
            continue

        sys.stdout.write(f"\r[*] n[255]=0x{last_byte:02x}  ")
        sys.stdout.flush()

        if n_int < (q_high << kbits):
            continue

        q = recover_q(n_int, q_high, kbits)
        if q is None:
            continue

        p = n_int // q
        if p * q != n_int:
            continue
        if (p & 0xFFFF) != p_low:
            # print(f"\n[!] p_low mismatch: 0x{p & 0xFFFF:04x} vs 0x{p_low:04x}")
            continue

        print(f"\n[+] *** CORRECT FACTORIZATION! ***")
        print(f"[+] n[255] = 0x{last_byte:02x}")
        print(f"[+] p = {hex(p)[:60]}...")
        print(f"[+] q = {hex(q)[:60]}...")

        phi = (p - 1) * (q - 1)
        d = pow(0x10001, -1, phi)
        pt_int = pow(int.from_bytes(ct, 'big'), d, n_int)
        pt = pt_int.to_bytes((pt_int.bit_length() + 7) // 8, 'big')
        print(f"\n[+] Decrypted ({len(pt)} bytes): {pt}")

        # Decode flag
        for encoding in ['utf-8', 'ascii', 'latin-1']:
            try:
                flag = pt.decode(encoding)
                print(f"[+] FLAG ({encoding}): {flag}")
                # Write key and docs
                from Crypto.PublicKey import RSA
                key = RSA.construct((n_int, 0x10001, d, p, q))
                open(os.path.join(BASE, "recovered_key.pem"), "wb").write(
                    key.export_key()
                )
                print(f"[+] Private key saved to recovered_key.pem")
                return
            except:
                continue
        
        # Try stripping trailing nulls/whitespace
        for s in [b'\x00', b'\xff', b' ']:
            pt = pt.rstrip(s)
        try:
            print(f"[+] FLAG (stripped): {pt.decode('utf-8')}")
            return
        except:
            print(f"[!] Raw hex: {pt.hex()}")
        return

    print("\n[-] No solution found.")


if __name__ == '__main__':
    main()
