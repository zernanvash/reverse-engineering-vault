#!/usr/bin/env python3
"""Approach 03 Solver (Expanded): Relaxed constraints without ASCII restriction."""

import z3

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]

CHAIN_INIT = 0xa5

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

def main():
    print("Testing relaxed flag bounds (0..255)...")
    found = 0
    for op_a_name, op_a_fn in OPS:
        for op_b_name, op_b_fn in OPS:
            for op_c_name, op_c_fn in OPS:
                s = z3.Solver()
                s.set("timeout", 2000)
                flag = [z3.BitVec(f"flag_{i}", 32) for i in range(16)]
                for i in range(16):
                    s.add(flag[i] >= 0, flag[i] <= 255)
                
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
                    res = bytes([m.eval(flag[i]).as_long() & 0xff for i in range(16)])
                    found += 1
                    print(f"[SAT #{found}] OP_A={op_a_name}, OP_B={op_b_name}, OP_C={op_c_name} -> {res}")

    print(f"Total SAT candidates found: {found}")

if __name__ == "__main__":
    main()
