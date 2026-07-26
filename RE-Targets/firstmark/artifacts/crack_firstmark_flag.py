#!/usr/bin/env python3
"""Exhaustive flag recovery script for firstmark."""

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

def main():
    print("Testing flag formulas derived from key tables...")
    
    # 1. key3 ^ text ^ key1
    f1 = bytes([key3[i] ^ text[i] ^ key1[i] for i in range(16)])
    print("Formula 1 (key3 ^ text ^ key1):", f1)
    
    # 2. key3 ^ text ^ key2
    f2 = bytes([key3[i] ^ text[i] ^ key2[i] for i in range(16)])
    print("Formula 2 (key3 ^ text ^ key2):", f2)
    
    # 3. key3 ^ text ^ key1 ^ key2
    f3 = bytes([key3[i] ^ text[i] ^ key1[i] ^ key2[i] for i in range(16)])
    print("Formula 3 (key3 ^ text ^ key1 ^ key2):", f3)
    
    # 4. key3 ^ text ^ 0x5a
    f4 = bytes([key3[i] ^ text[i] ^ 0x5a for i in range(16)])
    print("Formula 4 (key3 ^ text ^ 0x5a):", f4)
    
    # 5. key3 ^ text ^ 0xa5
    f5 = bytes([key3[i] ^ text[i] ^ 0xa5 for i in range(16)])
    print("Formula 5 (key3 ^ text ^ 0xa5):", f5)

    # 6. Cinderbound XOR variant: key3[i] ^ 0x5a ^ ((i*13)&0xff)
    f6 = bytes([key3[i] ^ 0x5a ^ ((i * 13) & 0xff) for i in range(16)])
    print("Formula 6 (Cinderbound 0x5a):", f6)

    # 7. Cinderbound ~0x5a (0xa5) variant: key3[i] ^ 0xa5 ^ ((i*13)&0xff)
    f7 = bytes([key3[i] ^ 0xa5 ^ ((i * 13) & 0xff) for i in range(16)])
    print("Formula 7 (Cinderbound 0xa5):", f7)

    # 8. Cinderbound text XOR: key3[i] ^ text[i] ^ ((i*13)&0xff)
    f8 = bytes([key3[i] ^ text[i] ^ ((i * 13) & 0xff) for i in range(16)])
    print("Formula 8 (key3 ^ text ^ idx13):", f8)

    # 9. key3[i] ^ text[i] ^ key1[i] ^ ((i*13)&0xff)
    f9 = bytes([key3[i] ^ text[i] ^ key1[i] ^ ((i * 13) & 0xff) for i in range(16)])
    print("Formula 9 (key3 ^ text ^ key1 ^ idx13):", f9)

    # 10. key3[i] ^ text[i] ^ key2[i] ^ ((i*13)&0xff)
    f10 = bytes([key3[i] ^ text[i] ^ key2[i] ^ ((i * 13) & 0xff) for i in range(16)])
    print("Formula 10 (key3 ^ text ^ key2 ^ idx13):", f10)

    # 11. Search over all single-byte XOR constants K in 0..255 for (key3[i] ^ text[i] ^ K):
    print("\n--- Searching for single-byte K where (key3 ^ text ^ K) starts with HTB{ ---")
    for k in range(256):
        res = bytes([key3[i] ^ text[i] ^ k for i in range(16)])
        if res.startswith(b"HTB{"):
            print(f"[FOUND!] K=0x{k:02x} ({k}): {res}")

    print("\n--- Searching for single-byte K where (key3 ^ K) starts with HTB{ ---")
    for k in range(256):
        res = bytes([key3[i] ^ k for i in range(16)])
        if res.startswith(b"HTB{"):
            print(f"[FOUND!] K=0x{k:02x} ({k}): {res}")

    print("\n--- Searching for single-byte K where (key3 ^ text ^ idx13 ^ K) starts with HTB{ ---")
    for k in range(256):
        res = bytes([key3[i] ^ text[i] ^ ((i*13)&0xff) ^ k for i in range(16)])
        if res.startswith(b"HTB{"):
            print(f"[FOUND!] K=0x{k:02x} ({k}): {res}")

if __name__ == "__main__":
    main()
