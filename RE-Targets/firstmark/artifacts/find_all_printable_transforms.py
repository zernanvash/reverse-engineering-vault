#!/usr/bin/env python3
"""Exhaustive search for 100% printable ASCII strings from a0_in_c under arbitrary byte transformations."""

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

def main():
    print("Searching for 100% printable ASCII strings under general transformations...")
    
    printable_matches = []
    
    # 1. Test single byte XOR key K: x = a0_in_c[i] ^ K
    for k in range(256):
        res = bytes([a0_in_c[i] ^ k for i in range(16)])
        if all(32 <= c < 127 for c in res):
            printable_matches.append((f"XOR 0x{k:02x}", res.decode('ascii')))
            
    # 2. Test single byte XOR + text: x = a0_in_c[i] ^ text[i] ^ K
    for k in range(256):
        res = bytes([a0_in_c[i] ^ text[i] ^ k for i in range(16)])
        if all(32 <= c < 127 for c in res):
            printable_matches.append((f"XOR text ^ 0x{k:02x}", res.decode('ascii')))

    # 3. Test single byte XOR + key1/key2: x = a0_in_c[i] ^ (key1[i]&7) ^ key2[i] ^ K
    for k in range(256):
        res = bytes([a0_in_c[i] ^ (key1[i]&7) ^ key2[i] ^ k for i in range(16)])
        if all(32 <= c < 127 for c in res):
            printable_matches.append((f"XOR (k1^k2) ^ 0x{k:02x}", res.decode('ascii')))

    # 4. Test single byte XOR + text + key1/key2: x = a0_in_c[i] ^ text[i] ^ (key1[i]&7) ^ key2[i] ^ K
    for k in range(256):
        res = bytes([a0_in_c[i] ^ text[i] ^ (key1[i]&7) ^ key2[i] ^ k for i in range(16)])
        if all(32 <= c < 127 for c in res):
            printable_matches.append((f"XOR (text^k1^k2) ^ 0x{k:02x}", res.decode('ascii')))

    # 5. Test (a0_in_c[i] ^ K) with bit shifts (e.g. shift high bit / mask)
    for k in range(256):
        res = bytes([(a0_in_c[i] ^ k) & 0x7f for i in range(16)])
        if all(32 <= c < 127 for c in res):
            printable_matches.append((f"XOR 0x{k:02x} & 0x7f", res.decode('ascii')))

    print(f"Total printable string matches found: {len(printable_matches)}")
    for name, text_str in printable_matches[:30]:
        print(f"  [{name}]: '{text_str}'")

if __name__ == "__main__":
    main()
