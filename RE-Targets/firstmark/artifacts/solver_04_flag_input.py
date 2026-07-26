#!/usr/bin/env python3
"""Approach 03 Solver: Search for (OP_A, OP_B, OP_C) and solve for flag[0..15].

Input model: flag[0..15] is unknown printable ASCII bytes.
Target: c_out & 0xff == key3[i] for each iteration i = 0..15.
"""

import sys
import z3

# Key tables
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

CHAIN_INIT = 0xa5

# Z3 operation builders
def op_xor(a, b): return a ^ b
def op_add(a, b): return a + b
def op_sub(a, b): return a - b
def op_subr(a, b): return b - a
def op_or(a, b): return a | b
def op_and(a, b): return a & b
def op_mul(a, b): return a * b

def op_rol(a, b):
    shift = b & 0x1f
    return z3.If(shift == 0, a, (a << shift) | z3.LShR(a, 32 - shift))

def op_ror(a, b):
    shift = b & 0x1f
    return z3.If(shift == 0, a, z3.LShR(a, shift) | (a << (32 - shift)))

OPS = [
    ("xor", op_xor),
    ("add", op_add),
    ("sub", op_sub),
    ("subr", op_subr),
    ("or", op_or),
    ("and", op_and),
    ("rol", op_rol),
    ("ror", op_ror),
    ("mul", op_mul),
]

def try_solve(op_a_name, op_a_fn, op_b_name, op_b_fn, op_c_name, op_c_fn):
    s = z3.Solver()
    s.set("timeout", 5000)
    
    # 16 unknown flag bytes
    flag = [z3.BitVec(f"flag_{i}", 32) for i in range(16)]
    
    for i in range(16):
        # Printable ASCII bounds for flag bytes
        s.add(flag[i] >= 32, flag[i] <= 126)
    
    chain = z3.BitVecVal(CHAIN_INIT, 32)
    
    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        target = key3[i]
        
        a_out = op_a_fn(flag[i], z3.BitVecVal(k1, 32))
        b_out = op_b_fn(a_out, z3.BitVecVal(k2, 32))
        c_out = op_c_fn(b_out, chain)
        
        s.add((c_out & 0xff) == z3.BitVecVal(target, 32))
        chain = c_out
        
    if s.check() == z3.sat:
        m = s.model()
        res_bytes = bytes([m.eval(flag[i]).as_long() & 0xff for i in range(16)])
        return res_bytes
    return None

def main():
    print("Searching for (OP_A, OP_B, OP_C) operation models with variable flag input...")
    total = len(OPS) ** 3
    count = 0
    found = 0
    
    for op_a_name, op_a_fn in OPS:
        for op_b_name, op_b_fn in OPS:
            for op_c_name, op_c_fn in OPS:
                count += 1
                flag_cand = try_solve(op_a_name, op_a_fn, op_b_name, op_b_fn, op_c_name, op_c_fn)
                if flag_cand:
                    found += 1
                    print(f"\n[FOUND #{found}] OP_A={op_a_name}, OP_B={op_b_name}, OP_C={op_c_name}")
                    print(f"Flag candidate: {flag_cand}")
                    try:
                        print(f"ASCII: {flag_cand.decode('ascii')}")
                    except:
                        pass
    
    print(f"\nCompleted search over {count} combinations. Found {found} candidate solutions.")

if __name__ == "__main__":
    main()
