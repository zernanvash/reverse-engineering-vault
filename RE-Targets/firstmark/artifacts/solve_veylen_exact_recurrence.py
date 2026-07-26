#!/usr/bin/env python3
"""Solve firstmark using Veylen's exact 3rd rune recurrence equation."""

import z3

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

STATE_INIT = 0xa5

def main():
    print("Testing exact Veylen recurrence with Z3 for printable flags...")
    
    # OP_A(x, k1) and OP_B(x, k2) candidates
    # We test:
    # 1. OP_A(x, k1) = x ^ k1
    # 2. OP_A(x, k1) = x ^ (k1 * 13)
    # 3. OP_A(x, k1) = x ^ text[i]
    # 4. OP_A(x, k1) = x ^ key1[i] ^ key2[i]
    
    # We solve for 16 printable ASCII flag characters:
    s = z3.Solver()
    flag = [z3.BitVec(f"flag_{i}", 32) for i in range(16)]
    
    # HTB{...}
    s.add(flag[0] == ord('H'))
    s.add(flag[1] == ord('T'))
    s.add(flag[2] == ord('B'))
    s.add(flag[3] == ord('{'))
    s.add(flag[15] == ord('}'))
    
    for i in range(4, 15):
        s.add(flag[i] >= 32, flag[i] <= 126)
        
    state = z3.BitVecVal(STATE_INIT, 32)
    carry = z3.BitVecVal(0, 32)
    
    # Unknown 8-bit / 32-bit transform key K for OP_A / OP_B
    K_a = z3.BitVec("K_a", 32)
    K_b = z3.BitVec("K_b", 32)
    
    for i in range(16):
        k1 = z3.BitVecVal(key1[i] & 7, 32)
        k2 = z3.BitVecVal(key2[i], 32)
        txt = z3.BitVecVal(text[i], 32)
        idx13 = z3.BitVecVal((i * 13) & 0xff, 32)
        target = z3.BitVecVal(key3[i], 32)
        
        # Candidate 1: a0_in_c = flag[i] ^ k1 ^ k2
        a0_in_c = flag[i] ^ k1 ^ k2 ^ K_a
        
        # Rune 3:
        # out = a0_in_c ^ state ^ carry
        # new_carry = a0_in_c & state
        # new_state = out
        out = a0_in_c ^ state ^ carry
        new_carry = a0_in_c & state
        new_state = out
        
        s.add((out & 0xff) == target)
        
        state = new_state
        carry = new_carry
        
    if s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(flag[i]).as_long() & 0xff for i in range(16)]).decode('ascii')
        print(f"\n!!! SOLVED !!!")
        print(f"FLAG: {flag_str}")
        print(f"K_a = 0x{m.eval(K_a).as_long():08x}")
    else:
        print("No solution under model 1")

if __name__ == "__main__":
    main()
