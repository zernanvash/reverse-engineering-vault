#!/usr/bin/env python3
"""
Verify byte alignment of known PEM fragments by counting bytes directly.
"""
import base64
import sys

PEM_PATH = "/home/kaizo/reverse-engineering-vault/RE-Targets/crypto_fractured_seal/artifacts/crypto_fractured_seal/fractured_seal.pem"

lines = [l.strip() for l in open(PEM_PATH) if not l.startswith('-----') and l.strip()]

print("=== PEM line-by-byte accounting ===")
cumulative_bytes = 0
for i, line in enumerate(lines):
    n_chars = len(line)
    n_bytes = 0
    known_chars = sum(1 for c in line if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=')
    
    # Full lines: n_chars/4*3 bytes
    if known_chars == n_chars:
        n_bytes = n_chars * 3 // 4
        status = "FULL"
    elif known_chars > 0:
        n_bytes = known_chars * 3 // 4
        status = f"{known_chars}/64 known"
    else:
        n_bytes = 0
        status = "NONE"
    
    print(f"  Line {i:2d}: chars={n_chars:2d} known={known_chars:2d} bytes={n_bytes:3d} [{status}]")
    cumulative_bytes += n_bytes
    
    # Show known fragment
    if known_chars > 0 and known_chars < n_chars:
        # Check where the known chars are
        known_at_start = 0
        for c in line:
            if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=':
                known_at_start += 1
            else:
                break
        
        known_at_end = 0
        for c in reversed(line):
            if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=':
                known_at_end += 1
            else:
                break
        
        if known_at_start == known_chars:
            decoded = base64.b64decode(line[:known_chars] + 'A' * (4 - known_chars % 4) * (known_chars % 4 != 0))[:known_chars * 3 // 4]
            print(f"       start_hex({known_at_start} chars): {decoded.hex()}")
            print(f"       cum_bytes_before: {cumulative_bytes - len(decoded)}")
            print(f"       cum_bytes_after: {cumulative_bytes}")
        elif known_at_end == known_chars:
            chunk = line[-known_chars:]
            pre_pad = (4 - len(chunk) % 4) % 4
            decoded = base64.b64decode('A' * pre_pad + chunk)
            byte_len = known_chars * 3 // 4
            decoded = decoded[-byte_len:] if byte_len > 0 else decoded
            print(f"       end_hex({known_at_end} chars): {decoded.hex()}")
            print(f"       cum_bytes_before: {cumulative_bytes - len(decoded)}")
            print(f"       cum_bytes_after: {cumulative_bytes}")
    
    if known_chars == n_chars and n_chars == 64:
        decoded = base64.b64decode(line)
        print(f"       hex: {decoded.hex()[:50]}...")

print(f"\nTotal known raw bytes: {cumulative_bytes}")

# Now reconstruct the tail fragment at line 13
print("\n=== Tail fragment analysis ===")
tail_line = lines[13]
tail_chars = tail_line[-12:]
print(f"Line 13 last 12 chars: '{tail_chars}'")
pre_pad = (4 - len(tail_chars) % 4) % 4
decoded = base64.b64decode('A' * pre_pad + tail_chars)
byte_len = 12 * 3 // 4  # 9 bytes
tail_bytes = decoded[-byte_len:]
print(f"Tail raw bytes ({len(tail_bytes)}): {tail_bytes.hex()}")
print(f"Interpretation:")
print(f"  bytes 0-1 (p_last_2):  {tail_bytes[0]:02x} {tail_bytes[1]:02x}")
print(f"  bytes 2-5 (q_header):  {tail_bytes[2]:02x} {tail_bytes[3]:02x} {tail_bytes[4]:02x} {tail_bytes[5]:02x}")
print(f"  bytes 6-8 (q_start):   {tail_bytes[6]:02x} {tail_bytes[7]:02x} {tail_bytes[8]:02x}")

# Verify with adjacent known lines
print("\n=== Adjacent known regions ===")
line14_raw = base64.b64decode(lines[14])
print(f"Line 14 ({len(line14_raw)} bytes): {line14_raw.hex()}")

line15_partial = lines[15][:30]
pad = (4 - len(line15_partial) % 4) % 4
line15_raw = base64.b64decode(line15_partial + 'A' * pad)[:22]
print(f"Line 15 prefix ({len(line15_raw)} bytes): {line15_raw.hex()}")

# Combined q high bytes
q_high = tail_bytes[6:] + line14_raw + line15_raw
print(f"\nq_high bytes: {len(q_high)} = {len(q_high)*8} bits")
print(f"q_high hex: {q_high.hex()}")

# What are the unknown bytes of q?
# q is 128 bytes total, we know len(q_high) bytes, unknown = 128 - len(q_high)
q_total_bytes = 128  # 1024-bit prime
q_unknown_bytes = q_total_bytes - len(q_high)
print(f"q total: {q_total_bytes} bytes = {q_total_bytes*8} bits")
print(f"q unknown: {q_unknown_bytes} bytes = {q_unknown_bytes*8} bits")

# Also verify the p_low
p_low = (tail_bytes[0] << 8) | tail_bytes[1]
print(f"\np_low (last 16 bits): 0x{p_low:04x}")

# Verify n
print("\n=== n verification ===")
# Known prefix: lines 0-4 fully + line 5 first 36 chars  
full_prefix_b64 = ''.join(lines[:5]) + lines[5][:36]
known_prefix = base64.b64decode(full_prefix_b64)
n_start = 12  # After SEQUENCE(4) + version(3) + n_tag(4) + n_pad(1) = 12
n_known = known_prefix[n_start:n_start+255]  # 255 bytes of n
print(f"n known bytes: {len(n_known)}")
print(f"n prefix hex ({len(n_known)} bytes): {n_known.hex()}")

# After n, we should have e and then d
e_start = n_start + 256  # n is 256 bytes
remaining = known_prefix[n_start+255:]  # bytes after n[0..254]
print(f"\nBytes after n[254] ({len(remaining)} raw bytes): {remaining.hex()}")
# These should be: n[255](unknown) + e(02 03 01 00 01) + start of d
# Since n[255] is unknown, the known bytes after n are from e and d
print(f"  If n[255] removed, expected e + d header: 02 03 01 00 01 02 82 01 01 00...")

