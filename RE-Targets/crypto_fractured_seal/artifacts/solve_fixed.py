#!/usr/bin/env python3
"""
RSA partial-key recovery solver for fractured_seal (HTB CTF challenge).
Fixed with correct constants, Howgrave-Graham lattice (m=4, t=4), and comprehensive root extraction.
"""

import sys
import os
import math
from math import comb
import numpy as np
from fpylll import IntegerMatrix, LLL

# Path to ciphertext
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ENC_PATH = os.path.join(SCRIPT_DIR, "crypto_fractured_seal", "flag.enc")
if not os.path.exists(ENC_PATH):
    # Fallback to current directory or relative path
    ENC_PATH = os.path.join(SCRIPT_DIR, "flag.enc")

# Correct extracted constants
n_prefix_hex = "8cae7d6a15e55fb6bea05fa3b7989cba4a4678d5d78103b80f78cf78b68602ea499ba6baf4f9d609fd16dd00e19823f12d8592af50b80efc4fdb7525bcff0b71fbbec3fa084b48c31e47e7bfe9b5424bbf8a2f707a1cbf89136e51e687f3c2b8000d1716f2686a4e48d08822e64b0ffc2b3218c4496d47bcf7c78b66360e600a00dbe7e22e38df603047962c97aef6b9e56f4eda27b648d67643ce7d9006f42108ff0cadcbb801eab6e13b1d59b6283c9d5348e388c173e6e870714e678d79c775945fac24da51604b2f1984f0f09b22ecbc849aa12fe883d4e7304d2f18a3cc684eda1cec71457d760da0a8e7aa0a7e2ce98bc1019078ed98a351dbf120"
q_high_hex = "c0b1b1709eff60282af463c34b5e9c1cf35912662b6d25fe6adcd40413b68cb620d106d77e2b532077d4fb9e43a88c4540e72ef826a1acf41044ea1900020f8342dd68677edd1dff"
p_low_expected = 0xDA6B
e = 0x10001
kbits = 448  # 1024 - 72*8 = 448

def solve_coppersmith(n, q_high_int, kbits, m=4, t=4):
    """
    Howgrave-Graham Coppersmith attack to recover unknown low bits of q.
    """
    A = q_high_int << kbits
    X = 1 << kbits
    dim = m + t + 1
    
    # Construct lattice matrix M (dim x dim)
    M = IntegerMatrix(dim, dim)
    
    row = 0
    # Row i for i in range(m): n^(m-i) * (A + X*y)^i
    for i in range(m):
        n_pow = m - i
        n_factor = n ** n_pow
        for j in range(i + 1):
            coeff = comb(i, j) * (A ** (i - j)) * (X ** j) * n_factor
            M[row, j] = coeff
        row += 1
        
    # Row i for i in range(m, m + t + 1): (A + X*y)^i
    for i in range(m, m + t + 1):
        for j in range(i + 1):
            coeff = comb(i, j) * (A ** (i - j)) * (X ** j)
            M[row, j] = coeff
        row += 1
        
    # Run LLL reduction
    L = LLL.reduction(M)
    
    # Check all rows in reduced basis
    for row_idx in range(dim):
        row_vec = [L[row_idx, col] for col in range(dim)]
        
        # Extract candidate roots y in [0, 1) from polynomial h(y) = sum row_vec[j] * y^j
        candidates_x0 = []
        
        # 1. Linear approximation: y0 = -v0 / v1
        if row_vec[1] != 0:
            x0_lin = (-row_vec[0] * X) // row_vec[1]
            candidates_x0.append(x0_lin)
            
        # 2. Polynomial root finding using numpy.roots
        # numpy.roots expects coefficients from highest degree to lowest
        coeffs_rev = [float(c) for c in reversed(row_vec)]
        # Trim leading zeros
        while len(coeffs_rev) > 1 and coeffs_rev[0] == 0:
            coeffs_rev.pop(0)
            
        if len(coeffs_rev) > 1:
            try:
                roots = np.roots(coeffs_rev)
                for r in roots:
                    if abs(r.imag) < 1e-4 and -0.2 <= r.real <= 1.2:
                        y0 = r.real
                        x0_poly = int(round(y0 * X))
                        candidates_x0.append(x0_poly)
            except Exception:
                pass
                
        # Test candidate x0 values and small search window around them
        for center_x0 in set(candidates_x0):
            # Check center and small offsets
            for offset in range(-100000, 100001):
                x_test = center_x0 + offset
                if x_test < 0 or x_test >= X:
                    continue
                q_cand = A + x_test
                if q_cand > 1 and n % q_cand == 0:
                    return q_cand
                    
                # Also try gcd in case of off-by-one or small divisor
                g = math.gcd(n, q_cand)
                if 1 < g < n:
                    return g

    return None

def decrypt_flag(ct_bytes, n, p, q):
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    ct = int.from_bytes(ct_bytes, 'big')
    pt_int = pow(ct, d, n)
    pt_bytes = pt_int.to_bytes((pt_int.bit_length() + 7) // 8, 'big')
    return pt_bytes

def main():
    if not os.path.exists(ENC_PATH):
        print(f"Error: Ciphertext file not found at {ENC_PATH}")
        sys.exit(1)
        
    with open(ENC_PATH, 'rb') as f:
        ct_bytes = f.read()
        
    n_prefix_int = int(n_prefix_hex, 16)
    q_high_int = int(q_high_hex, 16)
    
    print(f"[*] Starting solver for fractured_seal...")
    print(f"[*] q_high bits: {len(bytes.fromhex(q_high_hex)) * 8} bits")
    print(f"[*] Unknown low bits (kbits): {kbits}")
    print(f"[*] Expected p_low: 0x{p_low_expected:04X}")
    sys.stdout.flush()
    
    small_primes = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
    
    for last_byte in range(1, 256, 2):
        n_cand = (n_prefix_int << 8) | last_byte
        
        # Skip composite checks with small primes
        if any(n_cand % sp == 0 for sp in small_primes):
            continue
            
        print(f"Trying n[255] = 0x{last_byte:02x}...", end="", flush=True)
        
        q_cand = solve_coppersmith(n_cand, q_high_int, kbits, m=4, t=4)
        
        if q_cand is not None and 1 < q_cand < n_cand and n_cand % q_cand == 0:
            q = q_cand
            p = n_cand // q
            
            # Verify p_low match
            if (p & 0xFFFF) != p_low_expected:
                print(f" Found factor, but p_low 0x{p & 0xFFFF:04X} != 0x{p_low_expected:04X}. Continuing.")
                continue
                
            print(f" SUCCESS!")
            print("=" * 60)
            print(f"Candidate n[255] byte: 0x{last_byte:02x}")
            print(f"Full n hex: {hex(n_cand)}")
            print(f"Found q: {hex(q)}")
            print(f"Found p: {hex(p)}")
            print(f"Verification p * q == n: {p * q == n_cand}")
            print(f"Verification p & 0xFFFF == 0xDA6B: {(p & 0xFFFF) == 0xDA6B}")
            
            q_low = q & ((1 << kbits) - 1)
            print(f"q_low hex: {hex(q_low)}")
            
            pt_bytes = decrypt_flag(ct_bytes, n_cand, p, q)
            print(f"Decrypted plaintext (raw): {pt_bytes}")
            
            try:
                flag = pt_bytes.decode('utf-8').strip()
                print(f"FLAG: {flag}")
            except Exception:
                flag = pt_bytes.rstrip(b'\x00').decode('utf-8', errors='ignore').strip()
                print(f"FLAG (cleaned): {flag}")
                
            print("=" * 60)
            return
        else:
            print(" no factor.")
            
    print("[!] Failed to recover key with all candidates.")

if __name__ == '__main__':
    main()
