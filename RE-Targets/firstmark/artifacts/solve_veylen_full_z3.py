#!/usr/bin/env python3
"""Comprehensive Z3 solver using Veylen Marr's rune specifications.

Rune 3 (OP_C):
- out = a0 ^ state ^ carry
- carry = old_a0 & state
- carry starts at 0
- state starts at 0xA5 and becomes out each round.

We test variations of old_a0 interpretation and flag bounds.
"""

import z3

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]

STATE_INIT = 0xa5

def op_xor(a, b): return a ^ b
def op_add(a, b): return a + b
def op_sub(a, b): return a - b
def op_subr(a, b): return b - a
def op_or(a, b): return a | b
def op_and(a, b): return a & b
def op_id(a, b): return a

OPS = [
    ("xor", op_xor),
    ("add", op_add),
    ("sub", op_sub),
    ("subr", op_subr),
    ("or", op_or),
    ("and", op_and),
    ("id", op_id),
]

def main():
    print("Testing Z3 models with old_a0 variants and HTB{ prefix...")
    found_solutions = []
    
    for old_a0_var in ["op_c_input", "flag_input"]:
        for op_a_name, op_a_fn in OPS:
            for op_b_name, op_b_fn in OPS:
                s = z3.Solver()
                s.set("timeout", 2000)
                
                flag = [z3.BitVec(f"flag_{i}", 32) for i in range(16)]
                
                # Constrain printable ASCII
                for i in range(16):
                    s.add(flag[i] >= 32, flag[i] <= 126)
                
                # HTB{ ... } flag format
                s.add(flag[0] == ord('H'), flag[1] == ord('T'), flag[2] == ord('B'), flag[3] == ord('{'))
                s.add(flag[15] == ord('}'))
                
                state = z3.BitVecVal(STATE_INIT, 32)
                carry = z3.BitVecVal(0, 32)
                
                for i in range(16):
                    k1 = key1[i] & 7
                    k2 = key2[i]
                    target = key3[i]
                    
                    a_out = op_a_fn(flag[i], z3.BitVecVal(k1, 32))
                    b_out = op_b_fn(a_out, z3.BitVecVal(k2, 32))
                    
                    old_a0 = b_out if old_a0_var == "op_c_input" else flag[i]
                    
                    out = b_out ^ state ^ carry
                    new_carry = old_a0 & state
                    new_state = out
                    
                    s.add((out & 0xff) == z3.BitVecVal(target, 32))
                    
                    state = new_state
                    carry = new_carry
                    
                if s.check() == z3.sat:
                    m = s.model()
                    flag_bytes = bytes([m.eval(flag[i]).as_long() & 0xff for i in range(16)])
                    try:
                        flag_str = flag_bytes.decode('ascii')
                        print(f"\n!!! MATCH FOUND !!!")
                        print(f"Variant={old_a0_var}, OP_A={op_a_name}, OP_B={op_b_name}")
                        print(f"FLAG: {flag_str}")
                        found_solutions.append((flag_str, old_a0_var, op_a_name, op_b_name))
                    except:
                        pass
                        
    print(f"\nSearch finished. Found {len(found_solutions)} solutions.")

if __name__ == "__main__":
    main()
