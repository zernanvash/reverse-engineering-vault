#!/usr/bin/env python3
"""Z3 solver: OP_A(0, k1) = 8 unknown 32-bit constants.
Search over (OP_B, OP_C) candidates; Z3 finds the A[0..7] constants.
"""

import sys
import z3

# ===== Key data =====
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x17, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
CHAIN_INIT = 0xa5

# ===== Operation models (Z3 BitVec) =====
def z3_op_xor(a, b): return a ^ b
def z3_op_or(a, b): return a | b
def z3_op_and(a, b): return a & b
def z3_op_add(a, b): return a + b
def z3_op_sub(a, b): return a - b
def z3_op_subr(a, b): return b - a
def z3_op_mul(a, b): return a * b
def z3_op_id(a, b): return a
def z3_op_pass_rs2(a, b): return b
def z3_op_not(a, b): return ~a
def z3_op_neg(a, b): return -a

# --- Shift/rotate via LUT ---
# Z3 shifts use the full b, but custom ops likely use b & 0x1f (5 bits for 32-bit)
def z3_op_sll(a, b): return z3.If(b == 0, a, a << (b & 0x1f))
def z3_op_srl(a, b): return z3.If(b == 0, a, z3.LShR(a, b & 0x1f))
def z3_op_sra(a, b): return z3.If(b == 0, a, a >> (b & 0x1f))

def z3_op_rol(a, b):
    shift = b & 0x1f
    return z3.If(shift == 0, a, (a << shift) | z3.LShR(a, 32 - shift))

def z3_op_ror(a, b):
    shift = b & 0x1f
    return z3.If(shift == 0, a, z3.LShR(a, shift) | (a << (32 - shift)))


OP_CANDIDATES = [
    ("xor", z3_op_xor),
    ("or", z3_op_or),
    ("and", z3_op_and),
    ("add", z3_op_add),
    ("sub", z3_op_sub),
    ("subr", z3_op_subr),
    ("mul", z3_op_mul),
    ("id", z3_op_id),
    ("rs2", z3_op_pass_rs2),
    ("not", z3_op_not),
    ("neg", z3_op_neg),
    ("sll", z3_op_sll),
    ("srl", z3_op_srl),
    ("sra", z3_op_sra),
    ("rol", z3_op_rol),
    ("ror", z3_op_ror),
]


def build_constraints(op_b_fn, op_c_fn, timeout_ms=30000):
    """Build Z3 model and return (solver, A_vars) or None on timeout."""
    solver = z3.Solver()
    solver.set("timeout", timeout_ms)

    # 8 unknown 32-bit constants
    A = [z3.BitVec(f"A_{k}", 32) for k in range(8)]

    CHAIN_W = 32
    chain = z3.BitVecVal(CHAIN_INIT, CHAIN_W)

    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        target = key3[i]

        a_out = A[k1]
        b_out = op_b_fn(a_out, z3.BitVecVal(k2, 32))
        c_out = op_c_fn(b_out, chain)

        solver.add(c_out & 0xff == z3.BitVecVal(target, 32))
        chain = c_out

    return solver, A


def solve_for_ops(op_b_name, op_b_fn, op_c_name, op_c_fn):
    """Try to solve for a given (OP_B, OP_C) pair."""
    try:
        solver, A_vars = build_constraints(op_b_fn, op_c_fn, timeout_ms=60000)
    except z3.Z3Exception as e:
        return None

    result = solver.check()
    if result == z3.sat:
        model = solver.model()
        a_vals = [model.eval(A_vars[k]).as_long() for k in range(8)]
        return a_vals
    return None


def verify_solution(op_b_fn, op_c_fn, a_vals):
    """Verify solution produces all key3 bytes correctly."""
    chain = CHAIN_INIT
    results_32 = []
    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        target = key3[i]

        a_out = a_vals[k1]
        b_out = op_b_fn(a_out, k2) & 0xffffffff
        c_out = (op_c_fn(b_out, chain) & 0xffffffff)

        lo = c_out & 0xff
        if lo != target:
            return False, results_32
        results_32.append(c_out)
        chain = c_out
    return True, results_32


def chain_to_flag(results_32):
    """Try various flag derivations from chain results."""
    flags = []
    los = [r & 0xff for r in results_32] if results_32 else []

    flags.append(("raw_bytes", bytes(los) if len(los) == 16 else b""))
    text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
            0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]
    flags.append(("xor_text", bytes([los[i] ^ text[i] for i in range(16)]) if len(los) == 16 else b""))
    flags.append(("xor_key3", bytes([los[i] ^ key3[i] for i in range(16)]) if len(los) == 16 else b""))
    return flags


def main():
    total = len(OP_CANDIDATES) ** 2
    solved = 0
    print(f"Testing {total} (OP_B, OP_C) pairs with Z3")
    print(f"{'OP_B':>8} {'OP_C':>8} {'Result':>12} {'A[0..7]':>50}")
    print("-" * 80)

    for op_b_name, op_b_fn in OP_CANDIDATES:
        for op_c_name, op_c_fn in OP_CANDIDATES:
            result = solve_for_ops(op_b_name, op_b_fn, op_c_name, op_c_fn)

            if result is None:
                status = "Z3_ERROR"
            else:
                verified, chain_32 = verify_solution(op_b_fn, op_c_fn, result)
                if verified:
                    status = "SOLVED"
                    solved += 1
                    flags = chain_to_flag(chain_32)
                    print(f"\n{'='*80}")
                    print(f"!!! SOLUTION #{solved} !!!")
                    print(f"OP_B = {op_b_name:>8}, OP_C = {op_c_name:>8}")
                    print(f"A[0..7] = {[f'0x{v:08x}' for v in result]}")
                    print(f"A[0..7] (hex bytes): {bytes([v&0xff for v in result]).hex()}")
                    print(f"A[0..7] (decimal): {[v for v in result]}")
                    print(f"\n32-bit chain values (OP_C outputs):")
                    for i, c in enumerate(chain_32):
                        print(f"  [{i}] 0x{c:08x}  lo=0x{c&0xff:02x}  expect=0x{key3[i]:02x}  {'OK' if (c&0xff)==key3[i] else 'FAIL'}")

                    print(f"\nFlag candidates:")
                    for name, data in flags:
                        try:
                            as_str = data.decode('ascii')
                        except:
                            as_str = repr(data)
                        print(f"  {name}: {as_str}")
                else:
                    status = "Z3_SAT_BUT_FAIL"

            if solved > 0:
                print(f"\n{'-'*80}")
                print(f"Found {solved} solution(s). Stopping early.")
                return

    print(f"\nSolver complete. Found {solved} solutions across {total} pairs.")
    if solved == 0:
        print("\nNo solutions found. Possible reasons:")
        print("  1. OP_A constants are not the same for repeated k1 values (stateful)")
        print("  2. OP_B/OP_C use operations not in our candidate set")
        print("  3. The constraint model (low byte match) is wrong")
        print("  4. 32-bit chain propagation model is correct but ops are non-deterministic/stateful")


if __name__ == "__main__":
    main()
