#!/usr/bin/env python3
"""Exhaustive search over Rune 1 and Rune 2 operations using Veylen Marr's 3rd Rune state stream."""

import z3

# Key tables
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def main():
    print("Testing Rune 1 and Rune 2 operation definitions...")
    
    # OP_A(x, k1) operations:
    # 1. x ^ k1
    # 2. x + k1
    # 3. x - k1
    # 4. k1 - x
    # 5. ROL(x, k1)
    # 6. ROR(x, k1)
    # 7. x ^ ~k1
    # 8. x ^ (1 << k1)
    
    # OP_B(y, k2) operations:
    # 1. y ^ k2
    # 2. y ^ text[i]
    # 3. y ^ key3[i]
    # 4. y ^ text[i] ^ k2
    # 5. y + k2
    # 6. y - k2
    # 7. ROL(y, k2)
    # 8. ROR(y, k2)
    
    solutions = []
    
    for op_a_type in range(12):
        for op_b_type in range(12):
            flag = []
            for i in range(16):
                k1 = key1[i] & 7
                k2 = key2[i]
                txt = text[i]
                target_b = a0_in_c[i]
                
                # Invert OP_B: y from target_b
                if op_b_type == 0: y = target_b ^ k2
                elif op_b_type == 1: y = target_b ^ txt
                elif op_b_type == 2: y = target_b ^ txt ^ k2
                elif op_b_type == 3: y = (target_b - k2) & 0xff
                elif op_b_type == 4: y = (target_b + k2) & 0xff
                elif op_b_type == 5: y = (k2 - target_b) & 0xff
                elif op_b_type == 6: s = k2 & 7; y = (((target_b >> s) | (target_b << (8 - s)))) & 0xff if s!=0 else target_b
                elif op_b_type == 7: s = k2 & 7; y = (((target_b << s) | (target_b >> (8 - s)))) & 0xff if s!=0 else target_b
                elif op_b_type == 8: y = target_b ^ (1 << k2)
                elif op_b_type == 9: y = target_b ^ ((i * 13) & 0xff)
                elif op_b_type == 10: y = target_b ^ txt ^ ((i * 13) & 0xff)
                else: y = target_b
                
                # Invert OP_A: x from y
                if op_a_type == 0: x = y ^ k1
                elif op_a_type == 1: x = (y - k1) & 0xff
                elif op_a_type == 2: x = (y + k1) & 0xff
                elif op_a_type == 3: x = (k1 - y) & 0xff
                elif op_a_type == 4: s = k1 & 7; x = (((y >> s) | (y << (8 - s)))) & 0xff if s!=0 else y
                elif op_a_type == 5: s = k1 & 7; x = (((y << s) | (y >> (8 - s)))) & 0xff if s!=0 else y
                elif op_a_type == 6: x = y ^ (~k1 & 0xff)
                elif op_a_type == 7: x = y ^ (1 << k1)
                elif op_a_type == 8: x = y ^ txt
                elif op_a_type == 9: x = y ^ ((i * 13) & 0xff)
                elif op_a_type == 10: x = y ^ txt ^ k1
                else: x = y
                
                flag.append(x)
                
            res = bytes(flag)
            if res.startswith(b"HTB{") and res.endswith(b"}"):
                try:
                    asc = res.decode('ascii')
                    print(f"\n[FOUND FLAG!] OP_A={op_a_type}, OP_B={op_b_type} -> {asc}")
                    solutions.append(asc)
                except:
                    pass

    print(f"\nSearch complete. Found {len(solutions)} flag solutions.")

if __name__ == "__main__":
    main()
