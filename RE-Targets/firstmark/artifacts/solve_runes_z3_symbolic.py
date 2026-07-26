#!/usr/bin/env python3
"""Z3 symbolic solver for Rune 1 and Rune 2 lookup tables/functions."""

import z3

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]

def main():
    print("Solving symbolic Rune 1 and Rune 2 functions with Z3...")
    
    s = z3.Solver()
    
    # 16 unknown flag bytes
    flag = [z3.BitVec(f"flag_{i}", 8) for i in range(16)]
    
    # Flag format: HTB{...}
    s.add(flag[0] == ord('H'))
    s.add(flag[1] == ord('T'))
    s.add(flag[2] == ord('B'))
    s.add(flag[3] == ord('{'))
    s.add(flag[15] == ord('}'))
    
    for i in range(4, 15):
        # Printable ASCII flag characters: letters, numbers, underscores, hyphen
        # e.g., 'a'..'z', 'A'..'Z', '0'..'9', '_'
        ch = flag[i]
        is_upper = z3.And(ch >= ord('A'), ch <= ord('Z'))
        is_lower = z3.And(ch >= ord('a'), ch <= ord('z'))
        is_digit = z3.And(ch >= ord('0'), ch <= ord('9'))
        is_symbol = z3.Or(ch == ord('_'), ch == ord('-'))
        s.add(z3.Or(is_upper, is_lower, is_digit, is_symbol))
        
    # Rune 1 (OP_A) transform: f_A(x, k1) = x ^ A_lut[k1]  (where A_lut has 8 byte parameters)
    A_lut = [z3.BitVec(f"A_{k}", 8) for k in range(8)]
    
    # Rune 2 (OP_B) transform: f_B(y, k2) = y ^ B_lut[k2]  (where B_lut has 8 byte parameters)
    B_lut = [z3.BitVec(f"B_{k}", 8) for k in range(8)]
    
    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        target_b = a0_in_c[i]
        
        y = flag[i] ^ A_lut[k1]
        b_out = y ^ B_lut[k2]
        
        s.add(b_out == z3.BitVecVal(target_b, 8))
        
    if s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(flag[i]).as_long() for i in range(16)]).decode('ascii')
        print(f"\n!!! SOLUTION FOUND !!!")
        print(f"FLAG: {flag_str}")
        print("A_lut:", [hex(m.eval(A_lut[k]).as_long()) for k in range(8)])
        print("B_lut:", [hex(m.eval(B_lut[k]).as_long()) for k in range(8)])
    else:
        print("Unsat under LUT model")

if __name__ == "__main__":
    main()
