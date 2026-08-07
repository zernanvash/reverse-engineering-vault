#!/usr/bin/env python3
"""Debug Coppersmith convergence by trying simpler approach first."""
import sys, os, math, base64
from fpylll import IntegerMatrix, LLL

BASE = os.path.dirname(os.path.abspath(__file__))
PEM_PATH = os.path.join(BASE, "crypto_fractured_seal", "fractured_seal.pem")
ENC_PATH = os.path.join(BASE, "crypto_fractured_seal", "flag.enc")

# Extract known values (same as solver)
lines = [l.strip() for l in open(PEM_PATH) if not l.startswith('-----') and l.strip()]
b64 = ''.join(lines[:5]) + lines[5][:36]
raw = base64.b64decode(b64)
n_prefix = raw[12:12+256]  # 255 bytes
q_start = base64.b64decode('A'*4 + lines[13][-12:])[-9:][6:]  # C0 B1 B1
line14 = base64.b64decode(lines[14])
line15 = base64.b64decode(lines[15][:28])  # 21 bytes
q_high_raw = q_start + line14 + line15  # 72 bytes
q_high = int.from_bytes(q_high_raw, 'big')
p_low = (base64.b64decode('A'*4 + lines[13][-12:])[-9:][0] << 8) | \
        (base64.b64decode('A'*4 + lines[13][-12:])[-9:][1])
kbits = 448

# Test specific candidate
print("Testing specific n candidates...")
n_prefix_int = int.from_bytes(n_prefix, 'big')
ct = open(ENC_PATH, 'rb').read()
ct_int = int.from_bytes(ct, 'big')

A = q_high << kbits
X = 1 << kbits

# For a small number of candidates, try direct approach:
# Compute n / A and check if the result times back gives n
for last_byte in [0x01, 0x11, 0x21, 0x31, 0x41, 0x51, 0x61, 0x71, 0x81, 0x91, 0xA1, 0xB1, 0xC1, 0xD1, 0xE1, 0xF1]:
    n = (n_prefix_int << 8) | last_byte
    if n.bit_length() != 2048: continue
    if any(n % sp == 0 for sp in [3, 5, 7, 11]): continue
    
    # Direct check: n / A should be close to p
    p_approx = n // A
    # Error: n/A - p = n/A - n/q = n*(1/A - 1/q)
    # Since q = A + x, 1/A - 1/(A+x) = x/(A*(A+x)) ≈ x/(A*q)
    # Error ≈ n*x/(A*q) = p*q*x/(A*q) = p*x/A ≈ p*x/(q_high*2^kbits) 
    # ≈ 2^1024 * 2^448 / (2^576 * 2^448) = 2^1024/2^1024 = 1
    
    # Actually: n/A - p = n*(1/A - 1/q) = n*(q-A)/(A*q) = n*q_low/(A*q)
    # = p*q*q_low/(A*q) = p*q_low/A
    # ≈ 2^1024 * 2^448 / 2^1024 = 2^448
    
    # So p ≈ p_approx with error up to 2^448
    # But p has ~1024 bits, so error is relative error of 2^448/2^1024 = 2^-576
    
    q = n // p_approx
    if p_approx * q == n and 1 < q < n:
        print(f"n[255]=0x{last_byte:02x}: INSTANT FACTOR via n//A")
        if (q & 0xFFFF) == p_low or (p_approx & 0xFFFF) == p_low:
            print("  p_low MATCH!")
    
    # Check p_approx * A vs n
    diff = n - p_approx * A  # this equals p * q_low? No: n = p*(A+x) = p*A + p*x. diff = n - p_approx*A
    # If p_approx = p, then diff = p*x where x = q_low
    # But q_low < 2^448, and diff would be p*q_low ≈ 2^1024 * 2^448 = 2^1472, HUGE
    
    # Actually, try small q_low values
    for q_low_test in range(0, 1000):
        q_test = A + q_low_test
        if n % q_test == 0:
            p_test = n // q_test
            if p_test * q_test == n:
                print(f"n[255]=0x{last_byte:02x}: FOUND via q_low={q_low_test}")
                print(f"  p_low=0x{p_test & 0xFFFF:04x} vs expected 0x{p_low:04x}")
    
    # Try Coppersmith for this single case
    sys.stdout.write(f"\rn[255]=0x{last_byte:02x}: Coppersmith... ")
    sys.stdout.flush()
    
    beta = 0.5
    m = 4
    t = m
    dim = m + t + 1
    from math import comb
    
    M = IntegerMatrix(dim, dim)
    row = 0
    for i in range(m):
        nf = n ** (m - i)
        for j in range(i + 1):
            M[row, j] = comb(i, j) * pow(A, i - j) * pow(X, j) * nf
        row += 1
    for i in range(m, m + t + 1):
        for j in range(i + 1):
            if j < dim:
                M[row, j] = comb(i, j) * pow(A, i - j) * pow(X, j)
        row += 1
    
    L = LLL.reduction(M)
    
    # Check ALL rows for ALL possible small y values
    found = False
    for row_idx in range(dim):
        coeffs = [L[row_idx, col] for col in range(dim)]
        
        # Try small y values
        for y0 in range(-50000, 50001):
            q_cand = A + y0
            if 1 < q_cand < n and n % q_cand == 0:
                p_cand = n // q_cand
                if p_cand * q_cand == n:
                    print(f"\n  FOUND! y0={y0} q_low={y0 & 0xFFFFFFFF:08x}")
                    print(f"  p_low=0x{p_cand & 0xFFFF:04x} expected=0x{p_low:04x}")
                    found = True
                    break
        
        # Try with const term
        const = abs(coeffs[0])
        if const > 0 and const < 10**6 and not found:
            sqrt_c = int(math.isqrt(const))
            for d in range(1, min(sqrt_c + 1, 50000)):
                if const % d == 0:
                    for y0 in [d, -d]:
                        val = sum(c * pow(y0, j) for j, c in enumerate(coeffs))
                        if val == 0:
                            q_cand = A + y0
                            if 1 < q_cand < n and n % q_cand == 0:
                                p_cand = n // q_cand
                                if p_cand * q_cand == n:
                                    print(f"\n  FOUND via rational root! y0={y0}")
                                    print(f"  p_low=0x{p_cand & 0xFFFF:04x} expected=0x{p_low:04x}")
                                    found = True
                                    break
    
    if not found:
        # Try gcd approach
        for delta in range(-2000, 2001):
            g = math.gcd(n, A + delta)
            if 1 < g < n:
                p_cand = n // g
                if p_cand * g == n:
                    print(f"\n  FOUND via gcd! delta={delta}")
                    print(f"  p_low=0x{p_cand & 0xFFFF:04x} expected=0x{p_low:04x}")
                    found = True
                    break
    
    if not found:
        print(" NOT FOUND")

print("\nDone with quick check.")
