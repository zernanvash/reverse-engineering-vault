#!/usr/bin/env python3
"""Exhaustive search for printable 16-byte flags using Veylen's Rune 3 state stream."""

b_outs = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

def main():
    print("Searching for ALL printable 16-byte flag candidates...")
    
    # We test combinations of OP_A and OP_B inverses:
    # y = inv_B(b_outs[i], key2[i], text[i], i)
    # x = inv_A(y, key1[i]&7, text[i], i)
    
    results = []
    
    # OP_B inverses:
    b_inverses = [
        ("b^k2", lambda b, k1, k2, t, i: b ^ k2),
        ("b+k2", lambda b, k1, k2, t, i: (b + k2) & 0xff),
        ("b-k2", lambda b, k1, k2, t, i: (b - k2) & 0xff),
        ("k2-b", lambda b, k1, k2, t, i: (k2 - b) & 0xff),
        ("b^t", lambda b, k1, k2, t, i: b ^ t),
        ("b^t^k2", lambda b, k1, k2, t, i: b ^ t ^ k2),
        ("b^(i*13)", lambda b, k1, k2, t, i: b ^ ((i*13)&0xff)),
        ("b^t^(i*13)", lambda b, k1, k2, t, i: b ^ t ^ ((i*13)&0xff)),
        ("b^~k2", lambda b, k1, k2, t, i: b ^ (~k2 & 0xff)),
        ("b^(1<<k2)", lambda b, k1, k2, t, i: b ^ (1 << (k2&7))),
        ("rol(b,k2)", lambda b, k1, k2, t, i: (((b << (k2&7)) | (b >> (8-(k2&7))))) & 0xff if (k2&7)!=0 else b),
        ("ror(b,k2)", lambda b, k1, k2, t, i: (((b >> (k2&7)) | (b << (8-(k2&7))))) & 0xff if (k2&7)!=0 else b),
        ("id", lambda b, k1, k2, t, i: b),
    ]
    
    # OP_A inverses:
    a_inverses = [
        ("y^k1", lambda y, k1, k2, t, i: y ^ k1),
        ("y+k1", lambda y, k1, k2, t, i: (y + k1) & 0xff),
        ("y-k1", lambda y, k1, k2, t, i: (y - k1) & 0xff),
        ("k1-y", lambda y, k1, k2, t, i: (k1 - y) & 0xff),
        ("y^t", lambda y, k1, k2, t, i: y ^ t),
        ("y^t^k1", lambda y, k1, k2, t, i: y ^ t ^ k1),
        ("y^(i*13)", lambda y, k1, k2, t, i: y ^ ((i*13)&0xff)),
        ("y^t^(i*13)", lambda y, k1, k2, t, i: y ^ t ^ ((i*13)&0xff)),
        ("y^~k1", lambda y, k1, k2, t, i: y ^ (~k1 & 0xff)),
        ("y^(1<<k1)", lambda y, k1, k2, t, i: y ^ (1 << (k1&7))),
        ("rol(y,k1)", lambda y, k1, k2, t, i: (((y << (k1&7)) | (y >> (8-(k1&7))))) & 0xff if (k1&7)!=0 else y),
        ("ror(y,k1)", lambda y, k1, k2, t, i: (((y >> (k1&7)) | (y << (8-(k1&7))))) & 0xff if (k1&7)!=0 else y),
        ("id", lambda y, k1, k2, t, i: y),
    ]
    
    for name_b, fn_b in b_inverses:
        for name_a, fn_a in a_inverses:
            flag_b = []
            for i in range(16):
                b = b_outs[i]
                k1 = key1[i] & 7
                k2 = key2[i]
                t = text[i]
                
                y = fn_b(b, k1, k2, t, i)
                x = fn_a(y, k1, k2, t, i)
                flag_b.append(x)
                
            res = bytes(flag_b)
            # Count printable ASCII characters
            printable_count = sum(1 for c in res if 32 <= c < 127)
            if printable_count >= 14:
                asc = ''.join(chr(c) if 32 <= c < 127 else '.' for c in res)
                print(f"[HIGH PRINTABLE {printable_count}/16] A={name_a:12s} B={name_b:12s} -> {asc}")
                results.append((asc, name_a, name_b))

    print(f"\nSearch complete. Found {len(results)} high-printable candidate strings.")

if __name__ == "__main__":
    main()
