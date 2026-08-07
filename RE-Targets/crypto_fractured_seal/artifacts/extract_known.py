#!/usr/bin/env python3
"""
Precisely extract known key fragments from the damaged PEM.
Parse the DER structure to determine which bytes belong to which fields.
Then output the known parts of n, p, and q for Coppersmith recovery.
"""

import base64
from binascii import hexlify, unhexlify

import os
SCRIPT_DIR = os.path.join(os.path.dirname(__file__), "crypto_fractured_seal")
PEM_PATH = os.path.join(SCRIPT_DIR, "fractured_seal.pem")
ENC_PATH = os.path.join(SCRIPT_DIR, "flag.enc")

def load_pem_lines():
    with open(PEM_PATH, 'r') as f:
        lines = [l.strip() for l in f.readlines() if not l.startswith('-----') and l.strip()]
    return lines

def analyze_structure(lines):
    """Map out which regions of the DER are known/unknown."""
    # Track each line's status
    line_info = []
    for i, line in enumerate(lines):
        known = []
        unknown_prefix = 0
        for c in line:
            valid_b64 = c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/='
            if valid_b64 and c != '=':
                known.append(c)
            else:
                known.append(None)
        
        # Count consecutive known from start
        n_known_start = 0
        for c in known:
            if c is not None:
                n_known_start += 1
            else:
                break
        
        # Count consecutive known from end
        n_known_end = 0
        for c in reversed(known):
            if c is not None:
                n_known_end += 1
            else:
                break
        
        line_info.append({
            'line': line,
            'n_known_start': n_known_start,
            'n_known_end': n_known_end,
            'known_chars': sum(1 for c in known if c is not None)
        })
        
        if i < 5 or i == 14:
            known_fmt = 'ALL-KNOWN'
        elif line_info[i]['known_chars'] > 0:
            known_fmt = f"{line_info[i]['known_chars']}/64 known"
        else:
            known_fmt = 'ALL-STARS'
        
        print(f"Line {i:2d}: {known_fmt}")
        if line_info[i]['known_chars'] < 64 and line_info[i]['known_chars'] > 0:
            if line_info[i]['n_known_start'] > 0:
                print(f"       start: {lines[i][:line_info[i]['n_known_start']]}")
            if line_info[i]['n_known_end'] > 0:
                print(f"       end:   {lines[i][-line_info[i]['n_known_end']:]}")
    
    return line_info

def decode_b64_segment(b64_str):
    """Decode Base64 string, handling incomplete trailing chars."""
    # Pad to multiple of 4
    pad = 4 - (len(b64_str) % 4)
    if pad != 0 and pad != 4:
        b64_str += '=' * pad
    return base64.b64decode(b64_str)

def decode_known_start(lines, n_lines):
    """Decode the first n_lines fully-known lines."""
    b64 = ''.join(lines[:n_lines])
    return decode_b64_segment(b64)

def decode_partial_line(line, n_chars_from_start):
    """Decode first n_chars_from_start chars of a line."""
    if n_chars_from_start == 0:
        return b''
    chunk = line[:n_chars_from_start]
    padding = 4 - (len(chunk) % 4)
    if padding != 0 and padding != 4:
        chunk += 'A' * padding  # 'A' = 0 in base64, won't affect first bytes much
    return base64.b64decode(chunk)[:n_chars_from_start * 3 // 4]

def decode_partial_line_end(line, n_chars_from_end):
    """Decode last n_chars_from_end chars of a line."""
    if n_chars_from_end == 0:
        return b''
    chunk = line[-n_chars_from_end:]
    # Need to prepend padding (zeros) to make valid base64
    needed_prefix = (4 - len(chunk) % 4) % 4
    if needed_prefix > 0:
        chunk = 'A' * needed_prefix + chunk
    decoded = base64.b64decode(chunk)
    # The result gives us the LAST few bytes; we need to take from the END
    if needed_prefix > 0:
        # The decoded size is (len(chunk) * 3/4) bytes
        # We want only the part corresponding to our original chars
        decoded_len = n_chars_from_end * 3 // 4
        decoded = decoded[-decoded_len:] if decoded_len > 0 else decoded
    return decoded

def main():
    lines = load_pem_lines()
    print(f"Total data lines: {len(lines)}")
    print()
    
    line_info = analyze_structure(lines)
    
    print("\n" + "="*60)
    print("Decoding known fragments")
    print("="*60)
    
    # Lines 0-4 are fully known
    known_prefix = decode_known_start(lines, 5)
    print(f"\nLines 0-4: {len(known_prefix)} bytes known")
    print(f"Hex: {hexlify(known_prefix).decode()}")
    
    # Line 5: first 36 chars known
    line5_prefix = decode_partial_line(lines[5], 36)
    print(f"\nLine 5 first 36 chars: {len(line5_prefix)} bytes = {hexlify(line5_prefix).decode()}")
    
    # Combine known prefix (lines 0-5 partial)
    full_known_prefix = known_prefix + line5_prefix
    print(f"\nTotal known prefix: {len(full_known_prefix)} bytes")
    
    # Parse the DER structure to find n, e, d, p boundaries
    print("\n" + "="*60)
    print("DER Structure Analysis")
    print("="*60)
    print(f"Known prefix hex dump:")
    for i in range(0, len(full_known_prefix), 16):
        seg = full_known_prefix[i:i+16]
        hex_str = ' '.join(f'{b:02x}' for b in seg)
        ascii_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in seg)
        print(f"  {i:04x}: {hex_str:<48s}  {ascii_str}")
    
    # Extract n from DER
    data = full_known_prefix
    offset = 0
    
    # SEQUENCE: 30 82 04 a3
    assert data[0:2] == b'\x30\x82'
    seq_len = (data[2] << 8) | data[3]
    offset = 4
    print(f"\nSEQUENCE length: {seq_len} bytes (0x{seq_len:04x})")
    
    # version INTEGER: 02 01 00
    assert data[offset:offset+2] == b'\x02\x01'
    version = data[offset+2]
    offset += 3
    print(f"Version: {version}")
    
    # n INTEGER: 02 82 01 01 00 <256 bytes>
    assert data[offset:offset+2] == b'\x02\x82'
    n_len = (data[offset+2] << 8) | data[offset+3]
    offset += 4
    assert data[offset] == 0x00  # leading zero
    offset += 1
    n_bytes = data[offset:offset+min(n_len-1, len(data)-offset)]
    offset += n_len - 1
    print(f"n length (value, excl padding): {n_len-1} bytes (seen: {len(n_bytes)})")
    print(f"n prefix: {hexlify(n_bytes[:32]).decode()}...")
    print(f"n suffix: ...{hexlify(n_bytes[-16:]).decode()}")
    
    missing_n = n_len - 1 - len(n_bytes)
    print(f"n missing bytes at end: {missing_n}")
    
    # e INTEGER: 02 03 <3 bytes>
    if offset < len(data):
        assert data[offset:offset+2] == b'\x02\x03', f"Expected e at {offset}, got {hexlify(data[offset:offset+5])}"
        e_bytes = data[offset+2:offset+5]
        offset += 5
        e_val = int.from_bytes(e_bytes, 'big')
        print(f"e = {hex(e_val)}")
        
        # d INTEGER: 02 82 01 01 00 <256 bytes>
        if offset < len(data):
            assert data[offset:offset+2] == b'\x02\x82', f"Expected d at {offset}"
            d_len = (data[offset+2] << 8) | data[offset+3]
            offset += 4
            d_padding = data[offset]  # should be 0x00
            offset += 1
            d_known = data[offset:]
            print(f"d length (value, excl padding): {d_len-1} bytes (known: {len(d_known)})")
            print(f"d known prefix: {hexlify(d_known[:16]).decode()}...")
    
    print(f"\nRemaining known bytes in prefix: {len(data) - offset} bytes")
    
    # Now look at line 14 (data index 13) which has 12 known chars at end
    print("\n" + "="*60)
    print("Known tail fragment (Line 13, last 12 chars)")
    print("="*60)
    line13_tail = lines[13][-12:]
    print(f"Line 13 tail: '{line13_tail}'")
    tail_bytes = decode_partial_line_end(lines[13], 12)
    print(f"Decoded ({len(tail_bytes)} bytes): {hexlify(tail_bytes).decode()}")
    for b in tail_bytes:
        print(f"  0x{b:02x}")
    
    # Line 14 (data index 14) is all known
    print("\n" + "="*60)
    print("Line 14 - fully known (48 bytes)")
    print("="*60)
    line14_bytes = decode_b64_segment(lines[14])
    print(f"Length: {len(line14_bytes)} bytes")
    print(f"Hex: {hexlify(line14_bytes).decode()}")
    
    # Line 15 (data index 15): first 30 chars known
    print("\n" + "="*60)
    print("Line 15 - first 30 chars known")
    print("="*60)
    line15_prefix = decode_partial_line(lines[15], 30)
    print(f"Length: {len(line15_prefix)} bytes")
    print(f"Hex: {hexlify(line15_prefix).decode()}")
    
    # Now construct the complete key fragments
    # We need to figure out where in the DER the known fragments fall
    
    print("\n" + "="*70)
    print("RECONSTRUCTION ANALYSIS")
    print("="*70)
    
    # The tail at offset ??? is D2 6B 02 81 81 00 C0 B1 B1
    # 02 81 81 00 = INTEGER tag + 129-byte length + leading zero
    # This marks the boundary between two 1024-bit fields
    # D2 6B = last 2 bytes of previous field
    # C0 B1 B1 = first 3 bytes of next field value
    
    # Calculate absolute byte offsets:
    # Line 0-4: 5 * 64 = 320 chars = 240 bytes
    # Line 5: 36 known chars = 27 bytes  
    # UNKNOWN:
    # Line 5 remainder: 28 chars = 21 bytes
    # Line 6-12: 7 * 64 = 448 chars = 336 bytes
    # Line 13: first 52 chars = 39 bytes unknown
    # Total unknown before known tail: 21 + 336 + 39 = 396 bytes
    # 
    # Known tail at end of line 13: 12 chars = 9 bytes
    # offset of known tail = 240 + 27 + 396 = 663
    # tail is at offsets 663-671
    
    known_prefix_len = len(full_known_prefix)  # 267 bytes
    unknown_after_prefix = 21 + 336 + 39  # from partial line 5, lines 6-12, start of line 13
    tail_offset = known_prefix_len + unknown_after_prefix
    print(f"\nKnown prefix ends at byte: {known_prefix_len - 1}")
    print(f"Unknown region: {known_prefix_len} to {tail_offset - 1}")
    print(f"Known tail fragment at byte offsets: {tail_offset} to {tail_offset + 8}")
    print(f"  Tail bytes: {' '.join(f'{b:02x}' for b in tail_bytes)}")
    
    # In the DER, the structure is:
    # SEQUENCE (4), version (3), n (261), e (5), d (261), p (131), q (131), ...
    
    # n occupies bytes 7 to 267
    # e occupies bytes 268 to 272
    # d occupies bytes 273 to 533
    # p occupies bytes 534 to 664
    # q occupies bytes 665 to 795
    # dp occupies bytes 796 to 926
    # dq occupies bytes 927 to 1057
    # qinv occupies bytes 1058 to ...
    
    # But the SEQUENCE length is 1187, and we have 1185 bytes from the sum above,
    # so qinv might be 130 bytes (no leading zero) = 1058-1187
    
    # Known prefix = bytes 0-266 = first 267 bytes
    # This covers: SEQUENCE(4) + version(3) + n_header+pad(5) + n_value(255 of 256 bytes)
    # + e? No, e starts at 268, which is at offset 267. So e is NOT in known prefix.
    
    # Wait: n occupies bytes 7-267 (261 bytes).
    # Offset 7-10: n header (02 82 01 01) = 4 bytes
    # Offset 11: n padding (00) = 1 byte
    # Offset 12-267: n value (256 bytes)
    # Offset 268-272: e (5 bytes)
    # Offset 273-533: d (261 bytes)
    
    # Known prefix = bytes 0-266.
    # n value goes from 12 to 267.
    # So we have n bytes 12-266 = 255 bytes of n.
    # We're missing n[255] (the last byte at offset 267).
    
    # The tail fragment at offset 663-671:
    # 663-664 = last 2 bytes of some integer (D2 6B)
    # 665-671 = next INTEGER header + value start
    
    # If p is at 534-664 (131 bytes), then:
    # p header: 534-535 (02 81 81)
    # p padding: 536 (00)  
    # p value: 537-664 (128 bytes)
    # p value ends at 664: p[126]=D2, p[127]=6B
    
    # q is at 665-795 (131 bytes):
    # q header: 665-666 (02 81 81)
    # q padding: 667 (00)
    # q value: 668-795 (128 bytes)
    # q starts with: 00 C0 B1 B1... (with the leading zero, actual value = C0 B1 B1...)
    
    # First 3 bytes of q: C0 B1 B1
    
    # Then line 14 (fully known, 48 bytes) at offset 672-719
    # This would be: q value bytes 4-51 (q[4] to q[51])
    
    # Then line 15 prefix (22 bytes) at offset 720-741
    # This would be: q value bytes 52-73 (q[52] to q[73])
    
    print(f"\nFragment placement in DER:")
    print(f"  p value ends at byte 664 (last 2 bytes: D2 6B)")
    print(f"  q starts at byte 665 (header 02 81 81, pad 00, value starts: C0 B1 B1...)")
    print(f"  Line 14 (48 bytes) = q value bytes 4-51 at offset 672-719")
    print(f"  Line 15 prefix (22 bytes) = q value bytes 52-73 at offset 720-741")
    
    # Reconstruct q
    q_high_bytes = b'\xC0\xB1\xB1' + line14_bytes + line15_prefix
    print(f"\nReconstructed q high bytes:")
    print(f"  Total: {len(q_high_bytes)} bytes = {len(q_high_bytes)*8} bits")
    print(f"  Hex: {hexlify(q_high_bytes).decode()}")
    
    q_high = int.from_bytes(q_high_bytes, 'big')
    print(f"  Integer: {hex(q_high)}")
    
    unknown_q_bits = 1024 - len(q_high_bytes) * 8
    print(f"\nUnknown bits of q: {unknown_q_bits}")
    print(f"Coppersmith threshold (N^0.25): {(2048 * 0.25):.0f} bits")
    print(f"Need q high bits >= 1024 - 512 = 512 bits")
    print(f"  We have {len(q_high_bytes)*8} bits >= 512? {len(q_high_bytes)*8 >= 512}")
    
    # Output for solver
    print("\n" + "="*70)
    print("For Coppersmith solver:")
    print("="*70)
    print(f"n_hex = \"{hexlify(n_bytes).decode()}\"")
    print(f"n_missing_bytes = {missing_n}")
    print(f"q_high_hex = \"{hexlify(q_high_bytes).decode()}\"")
    print(f"q_high_bits = {len(q_high_bytes)*8}")
    print(f"unknown_bits = {unknown_q_bits}")
    print(f"e = 0x10001")
    
    # Also compute the known n (with brute-force for last byte if needed)
    n_full_hex = hexlify(n_bytes).decode()
    print(f"\nFull n (with wildcard for last byte): {n_full_hex[:-2]}XX")
    
    # Ciphertext
    enc = open(ENC_PATH, 'rb').read()
    print(f"\nCiphertext ({len(enc)} bytes): {hexlify(enc).decode()}")

if __name__ == '__main__':
    main()
