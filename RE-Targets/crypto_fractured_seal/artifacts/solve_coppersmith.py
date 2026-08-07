#!/usr/bin/env python3
"""
RSA partial-key recovery via Coppersmith (Howgrave-Graham formulation).
Known: top 584 bits of q, full n (last byte brute-forced), e = 0x10001
Target: recover full q, factor n, decrypt flag.
"""

import sys
import os
import math

from fpylll import IntegerMatrix, LLL

SCRIPT_DIR = os.path.join(os.path.dirname(__file__), "crypto_fractured_seal")
ENC_PATH = os.path.join(SCRIPT_DIR, "flag.enc")

# ============================================================
# Extracted known values
# ============================================================
n_prefix_hex = "8cae7d6a15e55fb6bea05fa3b7989cba4a4678d5d78103b80f78cf78b68602ea499ba6baf4f9d609fd16dd00e19823f12d8592af50b80efc4fdb7525bcff0b71fbbec3fa084b48c31e47e7bfe9b5424bbf8a2f707a1cbf89136e51e687f3c2b8000d1716f2686a4e48d08822e64b0ffc2b3218c4496d47bcf7c78b66360e600a00dbe7e22e38df603047962c97aef6b9e56f4eda27b648d67643ce7d9006f42108ff0cadcbb801eab6e13b1d59b6283c9d5348e388c173e6e870714e678d79c775945fac24da51604b2f1984f0f09b22ecbc849aa12fe883d4e7304d2f18a3cc684eda1cec71457d760da0a8e7aa0a7e2ce98bc1019078ed98a351dbf120"

q_high_hex = "c0b1b1709eff60282af463c34b5e9c1cf35912662b6d25fe6adcd40413b68cb620d106d77e2b532077d4fb9e43a88c4540e72ef826a1acf41044ea1900020f8342dd68677edd1dffae"

p_low = 0xD26B
e = 0x10001

def coppersmith_partial_q(n, q_high_int, kbits):
    """
    Recover unknown low bits of q using Coppersmith's method.
    
    Uses the full Howgrave-Graham construction with m and t parameters.
    """
    A = q_high_int << kbits  # q_high * 2^kbits
    X = 1 << kbits  # bound on x
    
    beta = 0.5  # q ≈ n^0.5
    
    # Choose m = ceil(beta * d / epsilon) for small epsilon
    # Larger m = better bound but larger lattice
    for m in range(3, 7):
        t = math.ceil(m * (1.0/beta - 1.0))  # t = m for beta=0.5
        dim = m * 1 + (t + 1) * 1  # d=1
        print(f"    m={m}, t={t}, dim={dim}")
        
        q = _coppersmith_impl(n, A, kbits, m, t, X)
        if q is not None:
            return q
    
    return None

def _coppersmith_impl(n, A, kbits, m, t, X):
    """Build lattice and run LLL for given Coppersmith parameters."""
    d = 1  # polynomial degree
    dim = m * d + (t + 1) * d  # total dimension
    
    from math import comb
    
    # Build matrix M (dim x dim)
    M = IntegerMatrix(dim, dim)
    
    # Row index
    row = 0
    
    # Shift polynomials with n factor (i = 0 to m-1)
    for i in range(m):
        n_pow = m - i
        n_factor = n ** n_pow
        # g_i(x) = n^(m-i) * f(x)^i
        # f(x) = A + x
        # f(Xy)^i = sum_{j=0}^{i} C(i,j) * A^(i-j) * X^j * y^j
        for j in range(i + 1):
            coeff = comb(i, j) * (A ** (i - j)) * (X ** j) * n_factor
            M[row, j] = coeff
        row += 1
    
    # Shift polynomials without n factor (i = m to m+t)
    for i in range(m, m + t + 1):
        # g_i(x) = f(x)^i
        for j in range(i + 1):
            coeff = comb(i, j) * (A ** (i - j)) * (X ** j)
            M[row, j] = coeff
        row += 1
    
    print(f"      Matrix built ({dim}x{dim}), running LLL...")
    sys.stdout.flush()
    
    # Run LLL
    L = LLL.reduction(M)
    print(f"      LLL done.")
    
    # Try each short vector as polynomial coefficients
    for row_idx in range(min(dim, 5)):  # Check first 5 rows
        coeffs = [L[row_idx, col] for col in range(dim)]
        
        # Try to find the root x_0 by checking gcd(n, coeffs[0])
        # Also try small values
        q = try_polynomial(coeffs, n, A, X)
        if q is not None:
            return q
    
    return None

def try_polynomial(coeffs, n, A, X):
    """
    Given coefficients of h(y) = sum coeffs[j] * y^j,
    try to find y_0 such that gcd(n, A + y_0) > 1.
    """
    dim = len(coeffs)
    
    # Method 1: Try y = 0
    if coeffs[0] != 0:
        g = math.gcd(n, abs(coeffs[0]))
        if g > 1 and g < n:
            candidate = g
            if n % candidate == 0:
                return candidate
    
    # Method 2: Find integer roots via rational root theorem
    # Any integer root y_0 must divide coeffs[0] (the constant term)
    const = coeffs[0]
    if const == 0:
        # h(0) = 0, try y=0 as root
        y0 = 0
        q_cand = A + y0
        if 1 < q_cand < n and n % q_cand == 0:
            return q_cand
    
    # Try divisors of const
    const_abs = abs(const)
    if const_abs > 0 and const_abs < 10**12:  # Only try if reasonable
        # Try small divisors first
        test_roots = []
        # Check small divisors
        for d in range(1, min(100000, int(math.sqrt(const_abs)) + 1)):
            if const_abs % d == 0:
                test_roots.extend([d, -d, const_abs // d, -(const_abs // d)])
        
        for y0 in set(test_roots):
            if abs(y0) >= X:
                continue
            # Check if y0 is actually a root
            val = sum(c * (y0 ** j) for j, c in enumerate(coeffs))
            if val == 0:
                q_cand = A + y0
                if 1 < q_cand < n and n % q_cand == 0:
                    return q_cand
    
    # Method 3: Try small y values directly
    for y0 in range(10000):
        for sgn in [1, -1]:
            y = y0 * sgn
            q_cand = A + y
            if 1 < q_cand < n and n % q_cand == 0:
                return q_cand
    
    # Method 4: Try gcd with (A + y) for small y
    for y0 in range(-1000, 1001):
        q_cand = A + y0
        if 1 < q_cand < n:
            g = math.gcd(n, q_cand)
            if g > 1 and g < n:
                return g
    
    return None

# ============================================================
# Alternative: Simple GCD approach
# ============================================================

def simple_gcd_approach(n, q_high_int, kbits):
    """
    Try simpler partial q recovery.
    Since we know top bits of q, try approximate division.
    """
    A = q_high_int << kbits
    
    # n // A gives approx p
    p_approx = n // A
    
    # The error in p_approx is bounded by the unknown bits of q
    # p = n / q = n / (A + x) = (n/A) / (1 + x/A)
    # = p_approx * (1 - x/A + (x/A)^2 - ...)
    # ≈ p_approx - p_approx * x/A
    
    # p_approx * x/A < p_approx * 2^kbits / A ≈ p_approx * 2^kbits / (q_high * 2^kbits)
    # = p_approx / q_high ≈ n/q^2 * q_high... hmm
    
    # Error bound on p_approx:
    # n/A - p = p*x/A < p * 2^kbits / (q_high*2^kbits) = p/q_high
    # ≈ 2^1024 / 2^584 = 2^440
    
    # So p ≈ p_approx with error < 2^440
    
    # Try a small range around p_approx
    # p_approx is ~1024 bits, scanning 2^440 range is impossible.
    
    return None

# ============================================================
# Main solver
# ============================================================

def decrypt(ct_bytes, n, p, q):
    """Decrypt flag using RSA private key."""
    phi = (p - 1) * (q - 1)
    d = pow(0x10001, -1, phi)
    ct = int.from_bytes(ct_bytes, 'big')
    pt_int = pow(ct, d, n)
    pt_bytes = pt_int.to_bytes((pt_int.bit_length() + 7) // 8, 'big')
    return pt_bytes

def main():
    with open(ENC_PATH, 'rb') as f:
        ct = f.read()
    print(f"Ciphertext: {len(ct)} bytes")
    
    q_high_int = int(q_high_hex, 16)
    n_prefix_int = int(n_prefix_hex, 16)
    
    kbits = 440
    known_q_bits = 584
    
    print(f"q high ({known_q_bits} bits): {hex(q_high_int)[:50]}...")
    print(f"Unknown low bits: {kbits}")
    print(f"Coppersmith threshold: {2048 * 0.25:.0f} bits")
    print(f"  {'PASS' if kbits <= 512 else 'FAIL'}")
    
    # Brute-force last byte of n (must be odd)
    print("\n=== Brute-forcing last byte of n ===")
    sys.stdout.flush()
    
    for last_byte in range(1, 256, 2):
        n_full_hex = n_prefix_hex + f"{last_byte:02x}"
        n_full_bytes = bytes.fromhex(n_full_hex)
        n_int = int.from_bytes(n_full_bytes, 'big')
        
        if n_int % 2 == 0:
            continue
        
        # Quick sanity: n should be congruent to 1 mod small primes (product of two primes)
        small_primes = [3, 5, 7, 11, 13]
        skip = False
        for sp in small_primes:
            # n ≡ 0 mod sp would mean sp divides n, impossible for RSA modulus
            if n_int % sp == 0:
                skip = True
                break
        if skip:
            continue
        
        A = q_high_int << kbits
        if n_int < A:
            continue
        
        print(f"\nTrying n last_byte = 0x{last_byte:02x} (n bits: {n_int.bit_length()})")
        sys.stdout.flush()
        
        # Try simple approach first: just compute n // A and see if it gives a factor
        p_approx = n_int // A
        if p_approx > 1 and p_approx < n_int:
            q_approx = n_int // p_approx
            if p_approx * q_approx == n_int and 1 < q_approx < n_int:
                print(f"  *** INSTANT FACTOR ***")
                p = p_approx
                q = q_approx
                pt = decrypt(ct, n_int, p, q)
                print(f"  FLAG: {pt.decode('utf-8', errors='replace')}")
                return
        
        # Coppersmith
        q = coppersmith_partial_q(n_int, q_high_int, kbits)
        
        if q is not None and 1 < q < n_int:
            p = n_int // q
            if p * q == n_int:
                print(f"\n  *** FOUND FACTORS! ***")
                print(f"  q = {hex(q)[:50]}...")
                print(f"  p = {hex(p)[:50]}...")
                print(f"  n == p*q: {n_int == p * q}")
                
                pt = decrypt(ct, n_int, p, q)
                print(f"\n  Decrypted ({len(pt)} bytes): {pt}")
                
                try:
                    flag = pt.decode('utf-8')
                    print(f"\n  FLAG: {flag}")
                    return
                except:
                    # Might need padding stripping
                    if pt[-1] < 256:
                        pt_stripped = pt.rstrip(b'\x00').rstrip(b'\xff')
                        try:
                            flag = pt_stripped.decode('utf-8')
                            print(f"\n  FLAG (stripped): {flag}")
                            return
                        except:
                            pass
                    print(f"  Raw hex: {pt.hex()}")
                    return
    
    print("\nNo solution found with any n candidate.")

if __name__ == '__main__':
    main()
