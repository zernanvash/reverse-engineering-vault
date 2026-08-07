import sys, os, math, base64
from math import comb
from fpylll import IntegerMatrix, LLL

BASE = os.path.dirname(os.path.abspath(__file__))
PEM_PATH = os.path.join(BASE, "crypto_fractured_seal", "fractured_seal.pem")
ENC_PATH = os.path.join(BASE, "crypto_fractured_seal", "flag.enc")

# Extract known data from PEM
lines = [l.strip() for l in open(PEM_PATH) if not l.startswith("-----") and l.strip()]

# n: first 255 bytes (DER offsets 12-266)
known_prefix = base64.b64decode("".join(lines[:5]) + lines[5][:36])
n_bytes = known_prefix[12:12+255]  # 255 bytes
n_prefix_int = int.from_bytes(n_bytes, "big")

# q_high: 3 (tail) + 48 (line 14) + 21 (line 15[0:28]) = 72 bytes = 576 bits
tail = base64.b64decode("A" * 4 + lines[13][-12:])[-9:]
q_start = tail[6:]  # c0 b1 b1 = 3 bytes
line14 = base64.b64decode(lines[14])  # 48 bytes
line15 = base64.b64decode(lines[15][:28])  # 21 bytes
q_high_bytes = q_start + line14 + line15
q_high = int.from_bytes(q_high_bytes, "big")

# p_low from tail
p_low = (tail[0] << 8) | tail[1]

e = 0x10001
kbits = 448  # unknown low bits of q
q_bits_known = 576

print(f"[*] n known: {len(n_bytes)} bytes + 1 unknown byte (2 candidates)")
print(f"[*] q_high: {len(q_high_bytes)} bytes = {q_bits_known} bits")
print(f"[*] kbits (unknown): {kbits}")
print(f"[*] p_low: 0x{p_low:04x}")
print(f"[*] n[255] candidates: 0x75, 0x77")
sys.stdout.flush()

def build_lattice(n, A, X, m=4, t=4):
    dim = m + t + 1
    M = IntegerMatrix(dim, dim)
    row = 0
    for i in range(m):
        nf = n ** (m - i)
        for j in range(i + 1):
            M[row, j] = comb(i, j) * pow(A, i - j) * pow(X, j) * nf
        row += 1
    for i in range(m, m + t + 1):
        for j in range(i + 1):
            M[row, j] = comb(i, j) * pow(A, i - j) * pow(X, j)
        row += 1
    return M, dim

# Try both n[255] candidates
for n_last_byte in [0x75, 0x77]:
    n_int = (n_prefix_int << 8) | n_last_byte
    if n_int % 2 == 0:
        continue
    print(f"\n[*] Trying n[255] = 0x{n_last_byte:02x}")
    sys.stdout.flush()
    
    A = q_high << kbits
    X = 1 << kbits
    
    if n_int < A:
        print("    n < A, skip")
        continue
    
    # Build and reduce lattice
    print(f"    Building lattice (m=4, t=4, dim=9)...")
    sys.stdout.flush()
    M, dim = build_lattice(n_int, A, X, m=4, t=4)
    
    print(f"    Running LLL...")
    sys.stdout.flush()
    L = LLL.reduction(M)
    print(f"    LLL complete.")
    sys.stdout.flush()
    
    # GCD root extraction
    # Collect ALL v_0 values from ALL LLL rows
    v0_values = []
    for row_idx in range(dim):
        v0 = L[row_idx, 0]  # constant term
        v0_values.append(v0)
    
    print(f"    v_0 values (abs) bit lengths: {[v.bit_length() for v in v0_values]}")
    sys.stdout.flush()
    
    # Compute gcd of all v_0 values
    from math import gcd as math_gcd
    g_all = 0
    for v in v0_values:
        g_all = math_gcd(g_all, abs(v))
    
    print(f"    gcd(all v_0) = {g_all.bit_length()} bits")
    if g_all > 1:
        print(f"    gcd(all v_0) hex: {hex(g_all)[:50]}...")
    sys.stdout.flush()
    
    # Try g_all as q_low candidate
    candidates_tried = set()
    
    def try_q_low(q_low_candidate, label=""):
        if q_low_candidate <= 0 or q_low_candidate >= X:
            return None
        if q_low_candidate in candidates_tried:
            return None
        candidates_tried.add(q_low_candidate)
        
        q_cand = A + q_low_candidate
        if q_cand > 1 and q_cand < n_int and n_int % q_cand == 0:
            p_cand = n_int // q_cand
            if p_cand * q_cand == n_int:
                print(f"\n  *** FACTOR FOUND via {label} ***")
                print(f"  q_low = {hex(q_low_candidate)}")
                print(f"  q = {hex(q_cand)[:50]}...")
                print(f"  p = {hex(p_cand)[:50]}...")
                print(f"  p_low = 0x{p_cand & 0xFFFF:04x} (expected 0x{p_low:04x})")
                sys.stdout.flush()
                return q_cand
        return None
    
    # Try g_all directly
    result = try_q_low(g_all, "gcd(all v_0)")
    if result:
        q = result
        p = n_int // q
    else:
        # Try subsets of v_0 values (remove one at a time)
        found = False
        for skip_idx in range(dim):
            subset = [v0_values[i] for i in range(dim) if i != skip_idx]
            g_subset = 0
            for v in subset:
                g_subset = math_gcd(g_subset, abs(v))
            if g_subset > 1 and g_subset != g_all:
                result = try_q_low(g_subset, f"gcd exclude row {skip_idx}")
                if result:
                    q = result
                    p = n_int // q
                    found = True
                    break
        
        if not found:
            # Try gcd of pairs
            for i in range(dim):
                for j in range(i+1, dim):
                    g_pair = math_gcd(abs(v0_values[i]), abs(v0_values[j]))
                    if g_pair > 1 and g_pair < X:
                        result = try_q_low(g_pair, f"gcd(row {i}, row {j})")
                        if result:
                            q = result
                            p = n_int // q
                            found = True
                            break
                if found:
                    break
        
        if not found:
            print(f"    No factor found via GCD approach")
            sys.stdout.flush()
            continue
    
    # If we got here, factorization found!
    if (p & 0xFFFF) != p_low:
        print(f"    p_low mismatch: 0x{p & 0xFFFF:04x} != 0x{p_low:04x}")
        print(f"    Continuing to next candidate...")
        sys.stdout.flush()
        continue
    
    print(f"  [*] p_low MATCHES!")
    sys.stdout.flush()
    
    # Decrypt flag
    ct = open(ENC_PATH, "rb").read()
    ct_int = int.from_bytes(ct, "big")
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    pt_int = pow(ct_int, d, n_int)
    pt_bytes = pt_int.to_bytes((pt_int.bit_length() + 7) // 8, "big")
    
    print(f"  [*] Decrypted ({len(pt_bytes)} bytes)")
    sys.stdout.flush()
    
    try:
        flag = pt_bytes.decode("utf-8").strip()
        print(f"  [*] FLAG: {flag}")
    except:
        flag = pt_bytes.rstrip(b"\x00").decode("utf-8", errors="ignore").strip()
        print(f"  [*] FLAG (cleaned): {flag}")
    
    # Save flag
    flag_path = os.path.join(BASE, "crypto_fractured_seal", "flag.txt")
    with open(flag_path, "w") as f:
        f.write(flag)
    print(f"  [*] Flag saved to {flag_path}")
    sys.stdout.flush()
    break

print("\nDone.")
