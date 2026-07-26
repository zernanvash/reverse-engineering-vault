#!/usr/bin/env python3
"""First Mark Solver: 32-bit precision for Veylen Marr's 3rd Rune stateful OP_C."""

import z3

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]

STATE_INIT = 0xa5

def op32_xor(a, b): return a ^ b
def op32_add(a, b): return a + b
def op32_sub(a, b): return a - b
def op32_subr(a, b): return b - a
def op32_or(a, b): return a | b
def op32_and(a, b): return a & b

def op32_rol(a, b):
    shift = b & 0x1f
    return z3.If(shift == 0, a, (a << shift) | z3.LShR(a, 32 - shift))

def op32_ror(a, b):
    shift = b & 0x1f
    return z3.If(shift == 0, a, z3.LShR(a, shift) | (a << (32 - shift)))

OPS = [
    ("xor", op32_xor),
    ("add", op32_add),
    ("sub", op32_sub),
    ("subr", op32_subr),
    ("or", op_or if 'op_or' in locals() else op32_or),
    ("and", op_and if 'op_and' in locals() else op32_and),
    ("rol", op32_rol),
    ("ror", op32_ror),
]

def main():
    print("Testing 32-bit OP_A and OP_B candidates with Veylen's 3rd Rune stateful OP_C...")
    solutions = []
    
    for op_a_name, op_a_fn in OPS:
        for op_b_name, op_b_fn in OPS:
            s = z3.Solver()
            s.set("timeout", 5000)
            
            flag = [z3.BitVec(f"flag_{i}", 32) for i in range(16)]
            
            # Constrain printable ASCII
            for i in range(16):
                s.add(flag[i] >= 32, flag[i] <= 126)
            
            # 32-bit state and carry
            state = z3.BitVecVal(STATE_INIT, 32)
            carry = z3.BitVecVal(0, 32)
            
            for i in range(16):
                k1 = key1[i] & 7
                k2 = key2[i]
                target = key3[i]
                
                a_out = op_a_fn(flag[i], z3.BitVecVal(k1, 32))
                b_out = op_b_fn(a_out, z3.BitVecVal(k2, 32))
                
                # OP_C:
                # out = b_out ^ state ^ carry
                # new_carry = b_out & state
                # new_state = out
                out = b_out ^ state ^ carry
                new_carry = b_out & state
                new_state = out
                
                s.add((out & 0xff) == z3.BitVecVal(target, 32))
                
                state = new_state
                carry = new_carry
                
            if s.check() == z3.sat:
                m = s.model()
                flag_bytes = bytes([m.eval(flag[i]).as_long() & 0xff for i in range(16)])
                try:
                    flag_str = flag_bytes.decode('ascii')
                    print(f"\n!!! SOLUTION FOUND !!!")
                    print(f"Model: OP_A={op_a_name}, OP_B={op_b_name}")
                    print(f"FLAG: {flag_str}")
                    solutions.append((flag_str, op_a_name, op_b_name))
                except:
                    print(f"Non-ASCII SAT: {flag_bytes}")

    print(f"\nSearch complete. Total valid ASCII solutions: {len(solutions)}")

if __name__ == "__main__":
    main()
