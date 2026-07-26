#!/usr/bin/env python3
"""Search for Rune 1 and Rune 2 definitions matching HTB{...} flag format."""

import z3

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def main():
    print("Searching for Rune 1 / Rune 2 mappings for flag[0..15]...")
    
    # Input prefix & suffix
    # HTB{...}
    
    # For i = 0..3: flag[i] = [0x48, 0x54, 0x42, 0x7b]
    # For i = 15: flag[15] = 0x7d
    
    # Let's inspect (flag[i], k1, k2, text, a0_in_c[i]) for i=0,1,2,3,15:
    known = [
        (0, ord('H'), 3, 3, 0x20, 0xb4),
        (1, ord('T'), 7, 2, 0x6b, 0xcf),
        (2, ord('B'), 1, 3, 0x65, 0x4e),
        (3, ord('{'), 5, 2, 0x65, 0xef),
        (15, ord('}'), 0, 3, 0x6c, 0xfc),
    ]
    
    for idx, inp, k1, k2, txt, target_a0 in known:
        print(f"i={idx:2d}: inp='{chr(inp)}' (0x{inp:02x}), k1={k1}, k2={k2}, text=0x{txt:02x} -> a0_in_c=0x{target_a0:02x}")

if __name__ == "__main__":
    main()
