#!/usr/bin/env python3
"""
Fixed RSA partial-key recovery solver for fractured_seal (HTB CTF).

Correct constants verified from PEM analysis:
  - p_low = 0xDA6B (last 2 bytes of p from tail fragment)
  - q_high = 72 bytes = 576 bits (3 from tail + 48 from line14 + 21 from line15_28chars)
  - kbits = 1024 - 576 = 448
  - n known: 255 bytes, last byte unknown (128 odd candidates)

Root extraction via binary search on polynomial g(x) derived from LLL short vector.
"""

import sys, os, math
from math import comb
from fpylll import IntegerMatrix, LLL

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ENC_PATH = os.path.join(SCRIPT_DIR, "crypto_fractured_seal", "flag.enc")

# ============================================================
# CORRECT constants (verified by PEM analysis)
# ============================================================
n_prefix_hex = "8cae7d6a15e55fb6bea05fa3b7989cba4a4678d5d78103b80f78cf78b68602ea499ba6baf4f9d609fd16dd00e19823f12d8592af50b80efc4fdb7525bcff0b71fbbec3fa084b48c31e47e7bfe9b5424bbf8a2f707a1cbf89136e51e687f3c2b8000d1716f2686a4e48d08822e64b0ffc2b3218c4496d47bcf7c78b66360e600a00dbe7e22e38df603047962c97aef6b9e56f4eda27b648d67643ce7d9006f42108ff0cadcbb801eab6e13b1d59b6283c9d5348e388c173e6e870714e678d79c775945fac24da51604b2f1984f0f09b22ecbc849aa12fe883d4e7304d2f18a3cc684eda1cec71457d760da0a8e7aa0a7e2ce98bc1019078ed98a351dbf120"

# q_high = 72 bytes = 576 bits (reliable: 3 tail + 48 line14 + 21 line15_prefix_28chars)
q_high_hex = "c0b1b1709eff60282af463c34b5e9c1cf35912662b6d25fe6adcd40413b68cb620d106d77e2b532077d4fb9e43a88c4540e72ef826a1acf41044ea1900020f8342dd68677edd1dff"

p_low_expected = 0xDA6B  # CORRECT! NOT 0xD26B
e = 0x10001
kbits = 448  # unknown low bits of q = 1024 - 576

# ============================================================
# Coppersmith with proper root extraction
# ============================================================

def eval_poly(coeffs, x):
    """Evaluate polynomial sum coeffs[j] * x^j using Horner's method."""
    result = 0
    for c in reversed(coeffs):
        result = result * x + c
    return result

def find_integer_root_binary_search(w, X, d):
    """
    Binary search for integer root x of polynomial w(x) = sum w_j x^j in [0, X).
    Returns x if w(x) == 0, None otherwise.
    Uses the Intermediate Value Theorem: sign change implies root.
    """
    # Evaluate at endpoints
    w0 = w[0]  # w(0) = constant term
    wX = eval_poly(w, X - 1)
    
    # Check endpoints first
    if w0 == 0:
        return 0
    # Check x = X-1 (the max possible value)
    # Actually check all small values too  
    for x_test in range(min(X - 1, 10000)):
        if eval_poly(w, x_test) == 0:
            return x_test
    
    # Check if signs differ (guarantees at least one root)
    if w0 == 0:
        return 0
    
    # Binary search using sign changes
    # w(x) = w_0 + w_1*x + ... + w_d*x^d
    # For large x, the leading term dominates, so w(x) ~ w_d * x^d
    # sign of w(x) for large x = sign(w_d) (since x^d > 0 for even d, sign of x^d for odd d)
    
    # We want to find x in [0, X) where w(x) changes sign
    # Use binary search on [0, X-1]
    lo, hi = 0, X - 1
    w_lo = w0
    
    if w_lo == 0:
        return 0
    
    # Find a hi where w(hi) has opposite sign
    # Try hi = X-1, X/2, etc.
    w_hi = wX
    if w_hi == 0:
        return hi
    
    # If no sign change in [0, X-1], try different approach
    if (w_lo > 0 and w_hi > 0) or (w_lo < 0 and w_hi < 0):
        # No sign change - the root might not be in this interval
        # Try subdividing: look for sign changes in subintervals
        return None
    
    # Binary search for sign change
    while hi - lo > 1:
        mid = (lo + hi) // 2
        w_mid = eval_poly(w, mid)
        if w_mid == 0:
            return mid
        if (w_lo > 0 and w_mid > 0) or (w_lo < 0 and w_mid < 0):
            lo = mid
            w_lo = w_mid
        else:
            hi = mid
            w_hi = w_mid
    
    # Check if lo or hi is the root
    if w_lo == 0:
        return lo
    if w_hi == 0:
        return hi
    return None

def extract_root_from_lll_vector(v, X, d, n, A):
    """
    Try to extract the root x_0 from an LLL short vector v.
    
    Given: h(y) = sum v_j * y^j with h(x_0/X) = 0
    We construct: g(x) = sum v_j * X^(d-j) * x^j
    Then g(x_0) = 0 and 0 <= x_0 < X.
    
    Uses multiple methods to find x_0.
    """
    d_actual = d  # degree is d
    
    # Construct g(x) coefficients: w_j = v_j * X^(d-j)
    w = []
    for j in range(d_actual + 1):
        w_j = v[j] * (X ** (d_actual - j))
        w.append(w_j)
    
    # Method 1: Linear approximation
    if v[1] != 0:
        x_approx = (-v[0] * X) // v[1]
        # Try x_approx and small range around it
        for delta in range(-100, 101):
            x_test = x_approx + delta
            if 0 <= x_test < X:
                q_test = A + x_test
                if 1 < q_test < n and n % q_test == 0:
                    return x_test
    
    # Method 2: Small values
    for x_test in range(min(X - 1, 1000)):
        q_test = A + x_test
        if 1 < q_test < n and n % q_test == 0:
            return x_test
    
    # Method 3: Binary search on g(x) for sign change roots
    x_root = find_integer_root_binary_search(w, X, d_actual)
    if x_root is not None:
        q_test = A + x_root
        if 1 < q_test < n and n % q_test == 0:
            return x_root
    
    # Method 4: Try the linear approximation with wider range (if first ~100 didn't work)
    if v[1] != 0:
        for delta in range(-100000, 100001):
            x_test = x_approx + delta
            if 0 <= x_test < X:
                q_test = A + x_test
                if q_test > 1 and n % q_test == 0:
                    return x_test
    
    # Method 5: Try gcd with A shifted by small deltas
    for delta in range(-100000, 100001):
        q_test = A + delta
        g = math.gcd(n, q_test)
        if 1 < g < n:
            return delta  # q = A + delta, return the delta
    
    return None

def solve_coppersmith(n, q_high_int, kbits, m=4, t=4):
    """Howgrave-Graham Coppersmith to recover unknown low bits of q."""
    A = q_high_int << kbits
    X = 1 << kbits
    dim = m + t + 1  # 9
    
    # Build lattice
    M = IntegerMatrix(dim, dim)
    row = 0
    
    for i in range(m):
        n_factor = n ** (m - i)
        for j in range(i + 1):
            coeff = comb(i, j) * (A ** (i - j)) * (X ** j) * n_factor
            M[row, j] = coeff
        row += 1
    
    for i in range(m, m + t + 1):
        for j in range(i + 1):
            coeff = comb(i, j) * (A ** (i - j)) * (X ** j)
            M[row, j] = coeff
        row += 1
    
    # Run LLL
    L = LLL.reduction(M)
    
    # Try each LLL row
    for row_idx in range(dim):
        v = [L[row_idx, col] for col in range(dim)]
        
        # Try to extract the root
        d = dim - 1  # polynomial degree
        x0 = extract_root_from_lll_vector(v, X, d, n, A)
        
        if x0 is not None:
            if isinstance(x0, int):
                q_cand = A + x0
                if 1 < q_cand < n and n % q_cand == 0:
                    return q_cand
    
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
        print(f"Error: Ciphertext not found at {ENC_PATH}")
        sys.exit(1)
    
    with open(ENC_PATH, 'rb') as f:
        ct_bytes = f.read()
    
    n_prefix_int = int(n_prefix_hex, 16)
    q_high_int = int(q_high_hex, 16)
    
    known_q_bits = len(bytes.fromhex(q_high_hex)) * 8
    print(f"[*] q_high: {known_q_bits} bits ({known_q_bits//8} bytes)")
    print(f"[*] Unknown q bits (kbits): {kbits}")
    print(f"[*] Expected p_low: 0x{p_low_expected:04X}")
    print(f"[*] Coppersmith threshold (N^0.25): 512 bits")
    print(f"[*] kbits <= 512? {kbits <= 512}")
    sys.stdout.flush()
    
    small_primes = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
    
    for last_byte in range(1, 256, 2):
        n_cand = (n_prefix_int << 8) | last_byte
        
        # Quick filter
        if any(n_cand % sp == 0 for sp in small_primes):
            continue
        
        print(f"[*] n[255]=0x{last_byte:02x} | Coppersmith...", end="", flush=True)
        
        q = solve_coppersmith(n_cand, q_high_int, kbits, m=4, t=4)
        
        if q is None:
            print(" FAIL")
            continue
        
        if n_cand % q != 0:
            print(" wrong_q")
            continue
        
        p = n_cand // q
        
        if (p & 0xFFFF) != p_low_expected:
            print(f" p_low=0x{p & 0xFFFF:04X} (expected 0x{p_low_expected:04X})")
            continue
        
        print(" SUCCESS!")
        print("=" * 60)
        print(f"n[255] = 0x{last_byte:02x}")
        print(f"q_low  = {q & ((1 << kbits) - 1)}")
        print(f"q      = {hex(q)}")
        print(f"p      = {hex(p)}")
        print(f"n == p*q: {p * q == n_cand}")
        print(f"p_low  : 0x{p & 0xFFFF:04X} (expected 0x{p_low_expected:04X})")
        
        pt = decrypt_flag(ct_bytes, n_cand, p, q)
        try:
            flag = pt.decode('utf-8').strip()
            print(f"FLAG: {flag}")
        except:
            flag = pt.rstrip(b'\x00').decode('utf-8', errors='ignore').strip()
            print(f"FLAG: {flag}")
        
        # Save flag
        flag_path = os.path.join(SCRIPT_DIR, "crypto_fractured_seal", "flag.txt")
        with open(flag_path, 'w') as f:
            f.write(flag)
        print(f"Flag saved to {flag_path}")
        print("=" * 60)
        return
    
    print("[!] Failed: no candidate produced valid factorization")

if __name__ == '__main__':
    main()
