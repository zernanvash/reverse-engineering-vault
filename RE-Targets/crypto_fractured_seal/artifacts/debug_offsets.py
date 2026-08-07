#!/usr/bin/env python3
"""Debug byte offsets of known fragments."""
import base64

PEM_PATH = "/home/kaizo/reverse-engineering-vault/RE-Targets/crypto_fractured_seal/artifacts/crypto_fractured_seal/fractured_seal.pem"
lines = [l.strip() for l in open(PEM_PATH) if not l.startswith('-----') and l.strip()]

VALID_B64 = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=')
cum = 0
for i, line in enumerate(lines):
    known = sum(1 for c in line if c in VALID_B64)
    print(f"Line {i:2d}: len={len(line):2d} known={known:2d} | bytes {cum}-{cum+47:3d}")
    
    if known == 64:
        line_raw = base64.b64decode(line)
        print(f"       FULLY KNOWN")
    
    elif known > 0:
        prefix_known = 0
        for c in line:
            if c in VALID_B64:
                prefix_known += 1
            else:
                break
        
        suffix_known = 0
        for c in reversed(line):
            if c in VALID_B64:
                suffix_known += 1
            else:
                break
        
        if prefix_known > 0 and prefix_known >= 4:
            n_full_groups = prefix_known // 4 * 4
            known_bytes = n_full_groups * 3 // 4
            print(f"       PREFIX {prefix_known} chars -> {known_bytes} bytes at offsets {cum}-{cum+known_bytes-1}")
            chunk = line[:n_full_groups]
            decoded = base64.b64decode(chunk)
            print(f"       hex ({len(decoded)}b): {decoded.hex()}")
        
        if suffix_known > 0 and suffix_known >= 4:
            known_bytes = suffix_known * 3 // 4
            known_start = cum + 48 - known_bytes
            print(f"       SUFFIX {suffix_known} chars -> {known_bytes} bytes at offsets {known_start}-{cum+47}")
            chunk = line[-suffix_known:]
            # Need to prepend padding
            pre_pad = (4 - suffix_known % 4) % 4
            if pre_pad > 0:
                chunk = 'A' * pre_pad + chunk
            decoded = base64.b64decode(chunk)
            # The last known_bytes are what we want
            decoded = decoded[-known_bytes:]
            print(f"       hex ({len(decoded)}b): {decoded.hex()}")
    
    cum += 48

print(f"\nTotal raw: {cum} bytes across {len(lines)} lines")
