#!/usr/bin/env python3
"""
RSA partial-key recovery via Coppersmith.
Known: top 584 bits of q, bottom 16 bits of p, full n (last byte unknown).
Strategy: Brute-force last byte of n, recover q via Coppersmith, 
verify against known p_low (0xD26B).
"""

import sys
import os
import math
from fpylll import IntegerMatrix, LLL

SCRIPT_DIR = os.path.join(os.path.dirname(__file__), "crypto_fractured_seal")
ENC_PATH = os.path.join(SCRIPT_DIR, "flag.enc")

# Known values
n_prefix_hex = "8cae7d6a15e55fb6bea05fa3b7989cba4a4678d5d78103b80f78cf78b68602ea499ba6baf4f9d609fd16dd00e19823f12d8592af50b80efc4fdb7525bcff0b71fbbec3fa084b48c31e47e7bfe9b5424bbf8a2f707a1cbf89136e51e687f3c2b8000d1716f2686a4e48d08822e64b0ffc2b3218c4496d47bcf7c78b66360e600a00dbe7e22e38df603047962c97aef6b9e56f4eda27b648d67643ce7d9006f42108ff0cadcbb801eab6e13b1d59b6283c9d5348e388c173e6e870714e678d79c775945fac24da51604b2f1984f0f09b22ecbc849aa12fe883d4e7304d2f18a3cc684eda1cec71457d760da0a8e7aa0a7e2ce98bc1019078ed98a351dbf120"
q_high_hex = "c0b1b1709eff60282af463c34b5e9c1cf35912662b6d25fe6adcd40413b68cb620d106d77e2b532077d4fb9e43a88c4540e72ef826a1acf41044ea1900020f8342dd68677edd1dffae"
p_low = 0xD26B
e = 0x10001

def coppersmith_recover_q(n, q_high_int, kbits):
    """Recover q using Coppersmith lattice."""
    A = q_high_int << kbits
    X = 1 << kbits
    
    beta = 0.5
    m = 3
    t = math.ceil(m * (1.0/beta - 1.0))
    
    d = 1
    dim = m * d + (t + 1) * d
    from math import comb
    
    M = IntegerMatrix(dim, dim)
    row = 0
    
    # Shift polynomials with n factor (i = 0 to m-1)
    for i in range(m):
        n_factor = n ** (m - i)
        for j in range(i + 1):
            coeff = comb(i, j) * (A ** (i - j)) * (X ** j) * n_factor
            M[row, j] = coeff
        row += 1
    
    # Shift polynomials without n factor (i = m to m+t)
    for i in range(m, m + t + 1):
        for j in range(i + 1):
            coeff = comb(i, j) * (A ** (i - j)) * (X ** j)
            if j < dim:
                M[row, j] = coeff
        row += 1
    
    L = LLL.reduction(M)
    
    # Try each reduced vector
    for row_idx in range(dim):
        coeffs = [L[row_idx, col] for col in range(dim)]
        
        # Method 1: Check small y values
        for y0 in range(-10000, 10001):
            q_cand = A + y0
            if 1 < q_cand < n and n % q_cand == 0:
                return q_cand
        
        # Method 2: Rational root theorem - check divisors of constant term
        const = coeffs[0]
        if const != 0:
            const_abs = abs(const)
            if const_abs < 10**9:  # Only if small enough
                for d in range(1, min(100000, int(math.sqrt(const_abs)) + 1)):
                    if const_abs % d == 0:
                        for y0 in [d, -d, const_abs // d, -(const_abs // d)]:
                            val = sum(c * (y0 ** j) for j, c in enumerate(coeffs))
                            if val == 0:
                                q_cand = A + y0
                                if 1 < q_cand < n and n % q_cand == 0:
                                    return q_cand
        
        # Method 3: Try gcd with small y shifts
        for y0 in range(-100, 101):
            g = math.gcd(n, A + y0)
            if g > 1 and g < n:
                return g
    
    return None

def decrypt(ct_bytes, n, p, q):
    """RSA decryption."""
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    ct = int.from_bytes(ct_bytes, 'big')
    pt_int = pow(ct, d, n)
    pt_bytes = pt_int.to_bytes((pt_int.bit_length() + 7) // 8, 'big')
    return pt_bytes

def main():
    with open(ENC_PATH, 'rb') as f:
        ct = f.read()
    print(f"Ciphertext: {len(ct)} bytes")
    
    q_high_int = int(q_high_hex, 16)
    kbits = 440
    
    print(f"Unknown low bits of q: {kbits}")
    print(f"Known low bits of p: 0x{p_low:04x}")
    
    # Brute-force last byte of n (odd only)
    for last_byte in range(1, 256, 2):
        n_full_hex = n_prefix_hex + f"{last_byte:02x}"
        n_bytes = bytes.fromhex(n_full_hex)
        n_int = int.from_bytes(n_bytes, 'big')
        
        if n_int % 2 == 0:
            continue
        if n_int.bit_length() != 2048:
            continue
        
        print(f"\nn last_byte=0x{last_byte:02x}")
        sys.stdout.flush()
        
        # Quick check: ensure small primes don't divide n
        skip = any(n_int % sp == 0 for sp in [3, 5, 7, 11, 13, 17, 19, 23, 29, 31])
        if skip:
            print(f"  (rejected: small prime divisor)")
            continue
        
        A = q_high_int << kbits
        if n_int < A:
            continue
        
        # Try Coppersmith
        q = coppersmith_recover_q(n_int, q_high_int, kbits)
        
        if q is None or not (1 < q < n_int):
            print(f"  (no factor found)")
            continue
        
        p = n_int // q
        if p * q != n_int:
            print(f"  (factorization incorrect)")
            continue
        
        print(f"  Found q! {hex(q)[:40]}...")
        print(f"  p mod 2^16 = 0x{p & 0xFFFF:04x} (expected 0x{p_low:04x})")
        
        # Verify against known p_low
        if (p & 0xFFFF) != p_low:
            print(f"  p_low mismatch, continuing...")
            continue
        
        print(f"  *** p_low MATCHES! This is the correct factorization ***")
        print(f"  p = {hex(p)[:60]}...")
        print(f"  q = {hex(q)[:60]}...")
        
        # Decrypt
        pt = decrypt(ct, n_int, p, q)
        print(f"\n  Decrypted ({len(pt)} bytes)")
        
        try:
            flag = pt.decode('utf-8')
            print(f"  FLAG: {flag}")
        except:
            # Try as text
            try:
                text = pt.decode('latin-1')
                print(f"  Text (latin-1): {text[:100]}")
            except:
                print(f"  Hex: {pt.hex()[:200]}")
            
            # Try stripping PKCS#1 padding
            if pt[0] == 0x02:
                # PKCS#1 v1.5 padding
                idx = pt.find(b'\x00', 1)
                if idx > 0:
                    data = pt[idx+1:]
                    try:
                        flag = data.decode('utf-8')
                        print(f"  FLAG (PKCS1 stripped): {flag}")
                        return
                    except:
                        pass
            elif pt[0] == 0x00:
                # Leading zero stripped, original may have had it
                # Re-pad and try
                pt_padded = b'\x00' + pt
                pt_int2 = int.from_bytes(pt_padded, 'big')
                if pow(pt_int2, e, n_int) == int.from_bytes(ct, 'big'):
                    print(f"  Repadded: {pt_padded.hex()[:100]}")
            
            # Print full hex
            print(f"  Full hex: {pt.hex()}")
        
        return  # Stop on first p_low match
    
    print("\nNo correct factorization found.")

if __name__ == '__main__':
    main()
