#!/usr/bin/env python3
"""Invert a0_in_c back to flag[0..15] using key1, key2, text, and index properties."""

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def main():
    print("a0_in_c:", [hex(b) for b in a0_in_c])
    
    # Try various inversions for flag[i]
    print("\nCandidate Flag Inversions:")
    
    # 1. flag[i] = a0_in_c[i] ^ ~(key1[i] & 7) ^ (something per i)
    for name, get_flag in [
        ("a0 ^ ~(k1&7)", lambda i: a0_in_c[i] ^ (~(key1[i]&7) & 0xff)),
        ("a0 ^ ~(k1&7) ^ k2", lambda i: a0_in_c[i] ^ (~(key1[i]&7) & 0xff) ^ key2[i]),
        ("a0 ^ text[i]", lambda i: a0_in_c[i] ^ text[i]),
        ("a0 ^ text[i] ^ (k1&7)", lambda i: a0_in_c[i] ^ text[i] ^ (key1[i]&7)),
        ("a0 ^ text[i] ^ k2", lambda i: a0_in_c[i] ^ text[i] ^ key2[i]),
        ("a0 ^ text[i] ^ (k1&7) ^ k2", lambda i: a0_in_c[i] ^ text[i] ^ (key1[i]&7) ^ key2[i]),
        ("a0 ^ (i*13)", lambda i: a0_in_c[i] ^ ((i*13)&0xff)),
        ("a0 ^ text[i] ^ (i*13)", lambda i: a0_in_c[i] ^ text[i] ^ ((i*13)&0xff)),
        ("a0 ^ text[i] ^ (k1&7) ^ (i*13)", lambda i: a0_in_c[i] ^ text[i] ^ (key1[i]&7) ^ ((i*13)&0xff)),
    ]:
        res = bytes([get_flag(i) & 0xff for i in range(16)])
        asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in res)
        print(f"{name:35s} -> {asc} | {res}")

    # Search for constant XOR modifier K such that formula produces HTB{
    print("\n--- Searching for K such that (a0_in_c ^ text ^ K) starts with HTB{ ---")
    for k in range(256):
        res = bytes([(a0_in_c[i] ^ text[i] ^ k) & 0xff for i in range(16)])
        if res.startswith(b"HTB{"):
            print(f"[FOUND!] K=0x{k:02x}: {res.decode('ascii')}")

    print("\n--- Searching for K such that (a0_in_c ^ ~(k1&7) ^ K) starts with HTB{ ---")
    for k in range(256):
        res = bytes([(a0_in_c[i] ^ (~(key1[i]&7)&0xff) ^ k) & 0xff for i in range(16)])
        if res.startswith(b"HTB{"):
            print(f"[FOUND!] K=0x{k:02x}: {res.decode('ascii')}")

    print("\n--- Searching for K such that (a0_in_c ^ k1 ^ k2 ^ K) starts with HTB{ ---")
    for k in range(256):
        res = bytes([(a0_in_c[i] ^ (key1[i]&7) ^ key2[i] ^ k) & 0xff for i in range(16)])
        if res.startswith(b"HTB{"):
            print(f"[FOUND!] K=0x{k:02x}: {res.decode('ascii')}")

    print("\n--- Searching for K such that (a0_in_c ^ text ^ (i*13) ^ K) starts with HTB{ ---")
    for k in range(256):
        res = bytes([(a0_in_c[i] ^ text[i] ^ ((i*13)&0xff) ^ k) & 0xff for i in range(16)])
        if res.startswith(b"HTB{"):
            print(f"[FOUND!] K=0x{k:02x}: {res.decode('ascii')}")

if __name__ == "__main__":
    main()
