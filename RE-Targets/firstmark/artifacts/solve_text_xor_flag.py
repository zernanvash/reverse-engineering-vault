#!/usr/bin/env python3
"""Solve First Mark flag including text[i] XOR in Rune 1 / Rune 2."""

import z3

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

def main():
    print("Testing Z3 models with text[i] XOR...")
    
    # Model: a0_in_c[i] = flag[i] ^ text[i] ^ A[k1] ^ B[k2] ^ (i * C)
    for C in range(256):
        s = z3.Solver()
        s.set("timeout", 1000)
        
        flag = [z3.BitVec(f"flag_{i}", 8) for i in range(16)]
        A = [z3.BitVec(f"A_{k}", 8) for k in range(8)]
        B = [z3.BitVec(f"B_{k}", 8) for k in range(8)]
        
        # HTB{...}
        s.add(flag[0] == ord('H'))
        s.add(flag[1] == ord('T'))
        s.add(flag[2] == ord('B'))
        s.add(flag[3] == ord('{'))
        s.add(flag[15] == ord('}'))
        
        for i in range(4, 15):
            ch = flag[i]
            is_alpha_num = z3.Or(
                z3.And(ch >= ord('a'), ch <= ord('z')),
                z3.And(ch >= ord('A'), ch <= ord('Z')),
                z3.And(ch >= ord('0'), ch <= ord('9')),
                ch == ord('_'),
                ch == ord('-')
            )
            s.add(is_alpha_num)
            
        for i in range(16):
            k1 = key1[i] & 7
            k2 = key2[i]
            txt = text[i]
            idx_mod = (i * C) & 0xff
            s.add(flag[i] ^ z3.BitVecVal(txt, 8) ^ A[k1] ^ B[k2] ^ z3.BitVecVal(idx_mod, 8) == z3.BitVecVal(a0_in_c[i], 8))
            
        if s.check() == z3.sat:
            m = s.model()
            flag_str = bytes([m.eval(flag[i]).as_long() for i in range(16)]).decode('ascii')
            print(f"\n!!! FLAG MATCH FOUND !!! C={C} (0x{C:02x})")
            print(f"FLAG: {flag_str}")

if __name__ == "__main__":
    main()
