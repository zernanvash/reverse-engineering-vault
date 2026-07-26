#!/usr/bin/env python3
"""Exact flag extraction for firstmark using 4-variable linear system."""

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]

def main():
    print("Solving 4-variable linear system for First Mark flag...")
    
    # We know:
    # K(3, 3) = 0xfc  => A[3] ^ B[3] = 0xfc
    # K(1, 3) = 0x0c  => A[1] ^ B[3] = 0x0c
    # K(0, 3) = 0x81  => A[0] ^ B[3] = 0x81
    # K(5, 2) = 0x94  => A[5] ^ B[2] = 0x94
    
    # K(k1, k2) = A[k1] ^ B[k2]
    # So:
    # A[3] = B[3] ^ 0xfc
    # A[1] = B[3] ^ 0x0c
    # A[0] = B[3] ^ 0x81
    # A[5] = B[2] ^ 0x94
    
    # For i=1 ('T'): K(7, 2) = flag[1] ^ a0[1] = 0x54 ^ 0xcf = 0x9b
    # A[7] = B[2] ^ 0x9b
    
    # Now A[0], A[1], A[3], A[5], A[7] are all known in terms of B[3] and B[2]!
    # Remaining unknown A's: A[2], A[4], A[6]
    # Remaining unknown B's: B[5], B[7]
    
    # Let's search over B[2], B[3], B[5], B[7] and A[2], A[4], A[6] (or test candidate flags)!
    import z3
    s = z3.Solver()
    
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
            ch == ord('_')
        )
        s.add(is_alpha_num)
        
    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        target_b = a0_in_c[i]
        s.add(flag[i] ^ A[k1] ^ B[k2] == z3.BitVecVal(target_b, 8))
        
    solutions = []
    while s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(flag[i]).as_long() for i in range(16)]).decode('ascii')
        solutions.append(flag_str)
        print(f"[FLAG FOUND!] {flag_str}")
        
        # Exclude this solution to find others
        block = []
        for i in range(16):
            block.append(flag[i] != m.eval(flag[i]).as_long())
        s.add(z3.Or(block))
        
        if len(solutions) >= 20:
            break

    print(f"\nTotal solutions found: {len(solutions)}")

if __name__ == "__main__":
    main()
