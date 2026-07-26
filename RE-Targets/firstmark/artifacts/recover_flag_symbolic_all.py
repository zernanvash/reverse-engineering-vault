#!/usr/bin/env python3
"""Solve all possible printable flags for firstmark using Z3 without index multiplier assumption."""

import z3

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]

def main():
    print("Enumerating valid CTF flags...")
    
    s = z3.Solver()
    s.set("timeout", 2000)
    
    flag = [z3.BitVec(f"flag_{i}", 8) for i in range(16)]
    A = [z3.BitVec(f"A_{k}", 8) for k in range(8)]
    B = [z3.BitVec(f"B_{k}", 8) for k in range(8)]
    
    # HTB{...}
    s.add(flag[0] == ord('H'))
    s.add(flag[1] == ord('T'))
    s.add(flag[2] == ord('B'))
    s.add(flag[3] == ord('{'))
    s.add(flag[15] == ord('}'))
    
    # Allow all printable ASCII
    for i in range(4, 15):
        s.add(flag[i] >= 32, flag[i] <= 126)
        
    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        s.add(flag[i] ^ A[k1] ^ B[k2] == z3.BitVecVal(a0_in_c[i], 8))
        
    solutions = []
    while s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(flag[i]).as_long() for i in range(16)]).decode('ascii')
        solutions.append(flag_str)
        print(f"[FOUND #{len(solutions)}] {flag_str}")
        
        # Block current flag assignment
        block = []
        for i in range(4, 15):
            block.append(flag[i] != m.eval(flag[i]).as_long())
        s.add(z3.Or(block))
        
        if len(solutions) >= 50:
            break

    print(f"\nTotal solutions found: {len(solutions)}")

if __name__ == "__main__":
    main()
