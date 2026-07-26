#!/usr/bin/env python3
"""Solve firstmark given known flag prefix HTB{ and suffix }."""

import z3

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

CHAIN_INIT = 0xa5

# Known prefix & suffix
# HTB{...}
PREFIX = b"HTB{"
SUFFIX = b"}"

print(f"Known prefix: {PREFIX}")
print(f"Known suffix: {SUFFIX}")

# Test algebraic models for OP_A, OP_B, OP_C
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
    matching_models = []
    print("\n--- PHASE 1: Filtering operation models against known HTB{ prefix ---")
    for op_a_name, op_a_fn in OPS:
        for op_b_name, op_b_fn in OPS:
            for op_c_name, op_c_fn in OPS:
                s = z3.Solver()
                s.set("timeout", 2000)
                
                chain = z3.BitVecVal(CHAIN_INIT, 32)
                for i in range(4): # check first 4 bytes HTB{
                    inp_byte = PREFIX[i]
                    k1 = key1[i] & 7
                    k2 = key2[i]
                    target = key3[i]
                    
                    a_out = op_a_fn(z3.BitVecVal(inp_byte, 32), z3.BitVecVal(k1, 32))
                    b_out = op_b_fn(a_out, z3.BitVecVal(k2, 32))
                    c_out = op_c_fn(b_out, chain)
                    s.add((c_out & 0xff) == z3.BitVecVal(target, 32))
                    chain = c_out
                
                if s.check() == z3.sat:
                    matching_models.append((op_a_name, op_a_fn, op_b_name, op_b_fn, op_c_name, op_c_fn))
                    print(f"[PREFIX MATCH] OP_A={op_a_name}, OP_B={op_b_name}, OP_C={op_c_name}")
    
    print(f"\nFound {len(matching_models)} operation models matching HTB{{ prefix.")
    
    print("\n--- PHASE 2: Solving full 16-byte flag for matching models ---")
    solutions = []
    for op_a_name, op_a_fn, op_b_name, op_b_fn, op_c_name, op_c_fn in matching_models:
        s = z3.Solver()
        s.set("timeout", 5000)
        flag = [z3.BitVec(f"flag_{i}", 32) for i in range(16)]
        
        # Add HTB{ prefix constraint
        for i in range(4):
            s.add(flag[i] == PREFIX[i])
        
        # Add } suffix constraint
        s.add(flag[15] == ord('}'))
        
        # Printable ASCII for middle bytes
        for i in range(4, 15):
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
            flag_bytes = bytes([m.eval(flag[i]).as_long() & 0xff for i in range(16)])
            try:
                flag_str = flag_bytes.decode('ascii')
                print(f"\n!!! VALID FLAG FOUND !!!")
                print(f"Model: OP_A={op_a_name}, OP_B={op_b_name}, OP_C={op_c_name}")
                print(f"Flag: {flag_str}")
                solutions.append((flag_str, op_a_name, op_b_name, op_c_name))
            except:
                print(f"Non-ASCII flag: {flag_bytes}")

if __name__ == "__main__":
    main()
