#!/usr/bin/env python3
"""Search for meaningful ASCII strings without HTB{ prefix assumption."""

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

def main():
    print("=== SEARCHING FOR ALL PRINTABLE ASCII STRINGS (NO HTB{ PREFIX) ===")
    
    # 1. Test OP_A and OP_B functions without HTB{ constraint
    b_inverses = [
        ("b^k2", lambda b, k1, k2, t, i: b ^ k2),
        ("b+k2", lambda b, k1, k2, t, i: (b + k2) & 0xff),
        ("b-k2", lambda b, k1, k2, t, i: (b - k2) & 0xff),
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
    
    a_inverses = [
        ("y^k1", lambda y, k1, k2, t, i: y ^ k1),
        ("y+k1", lambda y, k1, k2, t, i: (y + k1) & 0xff),
        ("y-k1", lambda y, k1, k2, t, i: (y - k1) & 0xff),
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
    
    matches = []
    for name_b, fn_b in b_inverses:
        for name_a, fn_a in a_inverses:
            flag_b = []
            for i in range(16):
                b = a0_in_c[i]
                k1 = key1[i] & 7
                k2 = key2[i]
                t = text[i]
                
                y = fn_b(b, k1, k2, t, i)
                x = fn_a(y, k1, k2, t, i)
                flag_b.append(x)
                
            res = bytes(flag_b)
            # Check if 100% printable ASCII
            if all(32 <= c < 127 for c in res):
                asc = res.decode('ascii')
                print(f"[100% PRINTABLE] A={name_a:12s} B={name_b:12s} -> '{asc}'")
                matches.append((asc, name_a, name_b))

    print(f"\nTotal 100% printable ASCII solutions (no HTB{{ requirement): {len(matches)}")

if __name__ == "__main__":
    main()
