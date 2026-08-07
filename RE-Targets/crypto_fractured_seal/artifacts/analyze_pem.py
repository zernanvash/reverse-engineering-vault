#!/usr/bin/env python3
"""
Analyze the damaged RSA private key PEM to determine:
- Which DER fields are intact
- What bits of the primes we know
- The best recovery approach
"""

import base64
import struct
from binascii import hexlify

PEM_PATH = "/home/kaizo/reverse-engineering-vault/RE-Targets/crypto_fractured_seal/artifacts/crypto_fractured_seal/fractured_seal.pem"
ENC_PATH = "/home/kaizo/reverse-engineering-vault/RE-Targets/crypto_fractured_seal/artifacts/crypto_fractured_seal/flag.enc"

def decode_pem_line(line):
    """Convert a PEM line to raw bytes, marking '*' as unknown (-1)."""
    vals = []
    for c in line.strip():
        if c == '*':
            vals.append(-1)
        elif 'A' <= c <= 'Z':
            vals.append(ord(c) - 65)
        elif 'a' <= c <= 'z':
            vals.append(ord(c) - 71)
        elif '0' <= c <= '9':
            vals.append(ord(c) + 4)
        elif c == '+':
            vals.append(62)
        elif c == '/':
            vals.append(63)
        elif c == '=':
            vals.append(None)  # padding
        else:
            # Non-base64 chars like spaces, unicode art
            vals.append(-2)  # garbage
    return vals

def sextets_to_bytes(sextets):
    """Convert list of 6-bit values (with -1 for unknown) to bytes, tracking known/unknown."""
    result = []
    known = []
    i = 0
    while i + 3 < len(sextets):
        s0, s1, s2, s3 = sextets[i], sextets[i+1], sextets[i+2], sextets[i+3]
        # Check how many are known
        unknown_count = sum(1 for s in [s0, s1, s2, s3] if s is None or s < 0)
        
        if unknown_count == 0:
            b0 = (s0 << 2) | (s1 >> 4)
            b1 = ((s1 & 0xf) << 4) | (s2 >> 2)
            b2 = ((s2 & 0x3) << 6) | s3
            result.extend([b0, b1, b2])
            known.extend([True, True, True])
        elif s0 is None or s0 < 0:
            # Unknown
            result.extend([0, 0, 0])
            known.extend([False, False, False])
        else:
            # Partial known - indicate this
            result.extend([0, 0, 0])
            known.extend([False, False, False])
        i += 4
    return result, known

def parse_pem():
    with open(PEM_PATH, 'r') as f:
        lines = f.readlines()
    
    # Skip header/footer
    data_lines = []
    for line in lines:
        line = line.strip()
        if line.startswith('-----'):
            continue
        if line:
            data_lines.append(line)
    
    print(f"Data lines: {len(data_lines)}")
    for i, line in enumerate(data_lines):
        known_chars = sum(1 for c in line if c != '*' and ord(c) < 128 and c not in ' ／、（ﾟ､｡７l~ヽじしf_,)ノ')
        print(f"  Line {i:2d}: len={len(line):2d} known_chars={known_chars:2d} | {line[:50]}...")
    
    # Convert each line to sextets
    all_sextets = []
    for line in data_lines:
        vals = decode_pem_line(line)
        all_sextets.extend(vals)
    
    print(f"\nTotal sextets: {len(all_sextets)}")
    print(f"Total bytes (if all known): {len(all_sextets) * 3 // 4}")
    
    known_sextets = sum(1 for s in all_sextets if s is not None and s >= 0)
    unknown_sextets = sum(1 for s in all_sextets if s is None or s < 0)
    print(f"Known sextets: {known_sextets}")
    print(f"Unknown sextets: {unknown_sextets}")
    
    # Convert to bytes with known/unknown tracking
    raw_bytes, byte_known = sextets_to_bytes(all_sextets)
    total_known = sum(byte_known)
    print(f"Raw bytes length: {len(raw_bytes)}")
    print(f"Known bytes: {total_known}/{len(raw_bytes)}")
    
    return raw_bytes, byte_known

def find_der_boundaries(data, known):
    """Walk through DER to find INTEGER boundaries."""
    i = 0
    fields = []
    while i < len(data) - 2:
        if not known[i]:
            # Can't parse from unknown
            i += 1
            continue
        
        tag = data[i]
        if tag == 0x30:  # SEQUENCE
            i += 1
            if known[i]:
                length, len_bytes = decode_der_length(data, known, i)
                if len_bytes > 0:
                    fields.append(('SEQUENCE', i-1, i+len_bytes+length-1, length))
                    i += len_bytes
                else:
                    i += 1
            else:
                i += 1
        elif tag == 0x02:  # INTEGER
            start = i
            i += 1
            if known[i]:
                length, len_bytes = decode_der_length(data, known, i)
                if len_bytes > 0:
                    end = i + len_bytes + length
                    val_bytes = data[i+len_bytes:i+len_bytes+length] if all(known[i+len_bytes:i+len_bytes+length]) else None
                    fields.append(('INTEGER', start, end-1, length, val_bytes))
                    i = end
                else:
                    i += 1
            else:
                i += 1
        else:
            i += 1
    
    return fields

def decode_der_length(data, known, pos):
    """Decode DER length at position pos."""
    if not known[pos]:
        return 0, -1
    first = data[pos]
    if first < 0x80:
        return first, 1
    elif first == 0x81:
        if pos + 1 < len(data) and known[pos+1]:
            return data[pos+1], 2
        return 0, -1
    elif first == 0x82:
        if pos + 2 < len(data) and known[pos+1] and known[pos+2]:
            return (data[pos+1] << 8) | data[pos+2], 3
        return 0, -1
    return 0, -1

raw_bytes, byte_known = parse_pem()

# Print the raw bytes with known/unknown marking
print("\nRaw bytes (first 300):")
for i in range(0, min(300, len(raw_bytes)), 16):
    seg = raw_bytes[i:i+16]
    kseg = byte_known[i:i+16]
    hex_str = ' '.join(f'{b:02x}' if k else '??' for b, k in zip(seg, kseg))
    marker = ''.join('.' if k else '?' for k in kseg)
    print(f"  {i:04x}: {hex_str:<48s} {marker}")

# Try to manually extract n from the DER
print("\n\n=== Attempting to extract n and partial q ===")

# The first 48 bytes should contain: SEQUENCE header, version INTEGER, n INTEGER header
# Let me decode the first 64 chars of line 2
pem_lines = [l.strip() for l in open(PEM_PATH).readlines() if not l.startswith('-----') and l.strip()]

# Decode known prefix
known_b64 = ''
for line in pem_lines:
    for c in line:
        if c != '*' and ord(c) < 128 and c not in ' ／、（ﾟ､｡７l~ヽじしf_,)ノ':
            known_b64 += c
        else:
            break  # stop at first unknown

print(f"Known b64 prefix length: {len(known_b64)}")

# Decode first part to get n
first_part = pem_lines[0] + pem_lines[1] + pem_lines[2] + pem_lines[3] + pem_lines[4] + pem_lines[5]
# Lines 0-5 are fully known (line 0 of data = PEM line 2 in file)
print(f"\nFirst 6 lines b64: {first_part}")
first_bytes = base64.b64decode(first_part)
print(f"First bytes length: {len(first_bytes)}")
print(f"First bytes hex: {hexlify(first_bytes).decode()[:200]}")
print(f"\nAll known first bytes:")
for i in range(0, len(first_bytes), 16):
    hex_str = ' '.join(f'{b:02x}' for b in first_bytes[i:i+16])
    print(f"  {i:04x}: {hex_str}")

# Now look at the partially known line 6 (index 6 in data = PEM line 8)
print(f"\n\n=== Line 6 (PEM line 8) ===")
print(f"Line: {pem_lines[6]}")
# 36 known chars + 28 stars
known_part = pem_lines[6][:36]
print(f"Known part: '{known_part}' (36 chars = 27 bytes)")
if known_part:
    partial = base64.b64decode(known_part + 'A=='*3)[:27]  # Pad properly
    print(f"Decoded: {hexlify(partial).decode()}")

print(f"\n=== Line 14 (PEM line 16) ===")
print(f"Line: '{pem_lines[14]}'")
known_tail = pem_lines[14][-12:]
print(f"Known tail: '{known_tail}' (12 chars = 9 bytes)")
if known_tail:
    tail_bytes = base64.b64decode('A'*52 + known_tail)[-9:]  # Prepend padding
    print(f"Tail decoded hex: {hexlify(tail_bytes).decode()}")
    print(f"Tail decoded: {' '.join(f'{b:02x}' for b in tail_bytes)}")

# Known part from line 6 + lines 7-13 (unknown) + line 14 partially known
print(f"\n=== What we know about n and the primes ===")
print(f"Lines 0-5 (288 bytes): FULLY KNOWN")
print(f" This covers DER header, version, n header, and first {len(first_bytes)-20} bytes of n")
print(f"Line 6 (48 bytes, first 27 known):")
print(f" Bytes 288-314 known = n continuation")
print(f"Lines 7-13 (336 bytes): COMPLETELY UNKNOWN")
print(f"Line 14 (48 bytes, last 9 known):")
print(f" Known 9 bytes at offset ~663-671 in raw data")
