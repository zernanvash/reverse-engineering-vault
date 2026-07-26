#!/usr/bin/env python3
"""Solve First Mark under full adder and 32-bit addition models for Rune 3."""

import z3

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

STATE_INIT = 0xa5

def main():
    print("Testing serial full adder models for Rune 3...")
    
    # Check bit-by-bit full adder or byte addition:
    # 1. 32-bit addition: out = (a0 + state + carry) & 0xffffffff
    #    new_carry = (a0 + state + carry) >> 32  (or bit carry)
    
    s = z3.Solver()
    flag = [z3.BitVec(f"flag_{i}", 8) for i in range(16)]
    
    # HTB{...}
    s.add(flag[0] == ord('H'))
    s.add(flag[1] == ord('T'))
    s.add(flag[2] == ord('B'))
    s.add(flag[3] == ord('{'))
    s.add(flag[15] == ord('}'))
    
    for i in range(4, 15):
        ch = flag[i]
        s.add(ch >= 32, ch <= 126)
        
    state = z3.BitVecVal(STATE_INIT, 32)
    carry = z3.BitVecVal(0, 32)
    
    # Model Rune 1 and Rune 2 as XOR/ADD with key1/key2/text
    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        txt = text[i]
        target = key3[i]
        
        # input transformed by Rune 1 & Rune 2
        a0 = z3.ZeroExt(24, flag[i]) ^ z3.BitVecVal(k1 ^ k2, 32)
        
        # Rune 3: out = a0 ^ state ^ carry, new_carry = a0 & state
        out = a0 ^ state ^ carry
        new_carry = a0 & state
        new_state = out
        
        s.add((out & 0xff) == z3.BitVecVal(target, 32))
        
        state = new_state
        carry = new_carry
        
    if s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(flag[i]).as_long() for i in range(16)]).decode('ascii')
        print(f"\n!!! MATCH FOUND !!! -> {flag_str}")
    else:
        print("Unsat under simple XOR model")

if __name__ == "__main__":
    main()
