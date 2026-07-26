#!/usr/bin/env python3
"""firstmark custom op solver with full 32-bit chain propagation.

Key insight from disassembly:
  - lbu a0, 0(t0) loads from BSS buffer (always 0, never written to)
  - mv a2, a0  updates chain with FULL 32-bit OP_C result (NOT byte-truncated)
  - The chain is the full 32-bit output of OP_C, carried across iterations
  - Only OP_D's comparison (if any) constrains the low byte against key3[i]

Operation model:
  - OP_A: CUSTOM-0, funct3=0, funct7=0   — f_A(rs1=0, rs2=key1[i])
  - OP_B: CUSTOM-0, funct3=1, funct7=0   — f_B(rs1=f_A_result, rs2=key2[i])
  - OP_C: CUSTOM-1, funct3=0, funct7=0   — f_C(rs1=f_B_result, rs2=chain_32bit)
  - OP_D: CUSTOM-1, funct3=0, funct7=1   — f_D(rs1=f_C_result, rs2=key3[i]); rd=x0

  OP_D writes to x0 (discarded). If it's a compare-and-trap, the low byte
  of f_C result must match key3[i] for the program to not crash.
"""

import struct
from itertools import product

# ===== Key data =====
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x17, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

CHAIN_INIT = 0xa5

# ===== Helper operations (32-bit) =====
def op32_xor(a, b): return (a ^ b) & 0xffffffff
def op32_or(a, b): return (a | b) & 0xffffffff
def op32_and(a, b): return (a & b) & 0xffffffff
def op32_add(a, b): return (a + b) & 0xffffffff
def op32_sub(a, b): return (a - b) & 0xffffffff
def op32_subr(a, b): return (b - a) & 0xffffffff  # reverse sub
def op32_mul(a, b): return (a * b) & 0xffffffff
def op32_sll(a, b): return (a << (b & 0x1f)) & 0xffffffff
def op32_srl(a, b): return (a >> (b & 0x1f)) & 0xffffffff
def op32_sra(a, b): return (a >> (b & 0x1f)) | ((-(a >> 31)) << (32 - (b & 0x1f))) & 0xffffffff
def op32_rol(a, b): return ((a << (b & 0x1f)) | (a >> (32 - (b & 0x1f)))) & 0xffffffff
def op32_ror(a, b): return ((a >> (b & 0x1f)) | (a << (32 - (b & 0x1f)))) & 0xffffffff
def op32_not(a, b): return (~a) & 0xffffffff  # ignores b
def op32_neg(a, b): return (-a) & 0xffffffff  # ignores b, two's complement
def op32_id(a, b): return a  # pass rs1 through (NOP-like)
def op32_pass_rs2(a, b): return b & 0xffffffff  # pass rs2 through
def op32_eq(a, b): return 0 if (a & 0xff) == (b & 0xff) else 1  # comparison model (0=pass)

# ===== Operation definitions =====
# OP_A sub-ops (8 variants, key1[i] & 7 selects the sub-operation)
# Each sub-op takes (input=0, key1_val) and returns 32-bit
OP_A_SUBOPS = [
    op32_xor, op32_or, op32_and, op32_add,
    op32_sub, op32_mul, op32_id, op32_pass_rs2,
    op32_sll, op32_srl, op32_not, op32_neg,
    op32_rol, op32_ror,
]

# OP_B and OP_C are each one 2-arg 32-bit operation (not key-indexed)
OP_B_CANDIDATES = [
    ("xor", op32_xor),
    ("or", op32_or),
    ("and", op32_and),
    ("add", op32_add),
    ("sub", op32_sub),
    ("subr", op32_subr),
    ("mul", op32_mul),
    ("sll", op32_sll),
    ("srl", op32_srl),
    ("sra", op32_sra),
    ("rol", op32_rol),
    ("ror", op32_ror),
    ("id", op32_id),
    ("rs2", op32_pass_rs2),
    ("not", op32_not),
    ("neg", op32_neg),
]

OP_C_CANDIDATES = OP_B_CANDIDATES  # same set

def test_op_set(op_a_subs, op_b_fn, op_c_fn, verbose=False):
    """Test a specific operation combination against all 16 iterations.
    
    Returns:
      (success, chain_values) where chain_values is list of 17 32-bit chain values
      (chain[0] = 0xa5, chain[1..16] = results of each iteration)
    """
    chain = CHAIN_INIT
    results = []
    
    for i in range(16):
        # OP_A(0, key1[i]): select sub-op based on key1[i] & 7
        k1 = key1[i] & 7
        sub_op = op_a_subs[k1]  # the specific sub-operation for this selector value
        a_out = sub_op(0, key1[i])
        
        # OP_B(a_out, key2[i])
        b_out = op_b_fn(a_out, key2[i])
        
        # OP_C(b_out, chain) — chain is the FULL 32-bit value
        c_out = op_c_fn(b_out, chain)
        
        # Check: low byte of c_out should match key3[i]
        byte_match = (c_out & 0xff) == key3[i]
        
        if not byte_match:
            if verbose:
                print(f"  FAIL at i={i}: c_out=0x{c_out:08x}, lo=0x{c_out&0xff:02x}, expect=0x{key3[i]:02x}")
            return False, []
        
        # Update chain with FULL 32-bit result (mv a2, a0)
        chain = c_out
        results.append(c_out)
    
    return True, [CHAIN_INIT] + results


def main():
    # Try OP_A as one function (same op for all 8 key1 selectors)
    # This tests the hypothesis that OP_A is the same operation for all sub-op slots
    print("=" * 70)
    print("Phase 1: OP_A = same op for all 8 selectors")
    print("Testing OP_A (14 candidates) × OP_B (16) × OP_C (16) = 3584 combos")
    print("=" * 70)
    
    count = 0
    solutions = []
    
    for op_a_fn in OP_A_SUBOPS:
        # Same function for all 8 sub-op slots
        op_a_subs = [op_a_fn] * 8
        
        for op_b_name, op_b_fn in OP_B_CANDIDATES:
            for op_c_name, op_c_fn in OP_C_CANDIDATES:
                count += 1
                ok, chains = test_op_set(op_a_subs, op_b_fn, op_c_fn)
                if ok:
                    solutions.append((op_a_fn.__name__, op_b_name, op_c_name, chains))
                    print(f"\n!!! SOLUTION !!!")
                    print(f"  OP_A: {op_a_fn.__name__} (all selectors)")
                    print(f"  OP_B: {op_b_name}")
                    print(f"  OP_C: {op_c_name}")
                    print(f"  Chain values:")
                    for i, c in enumerate(chains):
                        print(f"    chain[{i}] = 0x{c:08x}  (lo=0x{c&0xff:02x})")
    
    if not solutions:
        print(f"\nNo solution found with uniform OP_A (tried {count} combos)")
    else:
        print(f"\nFound {len(solutions)} solution(s)")
        return
    
    # Phase 2: Try different OP_A sub-ops for different key1 values
    # Since key1[i] & 7 takes values {0,1,2,3,4,5,6,7}, there are 8 slots.
    # 14^8 is too many, so we try targeted combinations.
    print("\n" + "=" * 70)
    print("Phase 2: OP_A selects different ops per key1 value")
    print("Testing with OP_A sub-ops as function of key1[i]")
    print("=" * 70)
    
    # Approach: for each (OP_B, OP_C) pair, solve for what OP_A(k1) must produce
    # Backwards: we need OP_C(OP_B(OP_A(0, k1), key2[i]), chain[i]) & 0xff = key3[i]
    # 
    # For iteration 0: k1=3, k2=3, chain=0xa5, target=0x17
    # OP_A(0,3) = a  (unknown 32-bit)
    # OP_B(a, 3) = b  
    # OP_C(b, 0xa5) must have low byte = 0x17
    
    # Try each OP_B and OP_C combination, and compute what OP_A(0, k1) must produce
    # going backwards through OP_C then OP_B
    for op_b_name, op_b_fn in OP_B_CANDIDATES:
        for op_c_name, op_c_fn in OP_C_CANDIDATES:
            # For each iteration, we know: chain[i], key1[i], key2[i], key3[i]
            # We need to find OP_A(0, key1[i]) such that the full chain works
            
            # For the first iteration: chain = 0xa5, we just need OP_A(0,3)
            # such that OP_C(OP_B(f_A(0,3), 3), 0xa5) & 0xff = 0x17
            
            # We don't know OP_A, but we know it's a function of key1[i] & 7.
            # So at most 8 values need to be determined.
            
            # For iterations with the SAME (k1, k2) pair but DIFFERENT chain:
            # The chain is the FULL 32-bit value from the previous iteration.
            # Different chains can produce different results even with same ops.
            
            # Brute-force: enumerate all possible values for the 8 OP_A outputs
            # (each is a 32-bit value, so exhaustive is impossible).
            # Instead, try to work backwards from the chain.
            
            # Actually, let's try: for each (k1, k2) pair, what value could OP_A
            # produce that would make the rest work for the specific chain?
            
            # This is getting complex. Let me try a more targeted search:
            # Assume OP_A is one of the simple operations, and its k1-dependence
            # is just natural (e.g., OP_A(0, k1) = k1 if it's OP_PASS_RS2)
            
            pass  # will implement if Phase 1 fails

    if not solutions:
        print("Phase 2 requires more targeted search — running Phase 3")
        phase3_search()


def phase3_search():
    """Exhaustive search over the 8 OP_A sub-op slots with restricted candidate set.
    
    Since key1 has period 8 covering all values {0..7}, we need to assign an
    operation to each selector. We try the top 6 most likely candidates.
    """
    print("\n" + "=" * 70)
    print("Phase 3: Restricted OP_A sub-op search (6 candidates per slot)")
    print("6^8 = 1,679,616 combos × 16 × 16 (OP_B × OP_C) = 430M → too many")
    print("Using constraint propagation to reduce search space")
    print("=" * 70)
    
    # Top candidates for OP_A sub-ops (based on what makes sense for a hw impl):
    top_ops = [
        ("xor", op32_xor),
        ("add", op32_add),
        ("sub", op32_sub),
        ("or", op32_or),
        ("and", op32_and),
        ("pass_rs2", op32_pass_rs2),
    ]
    
    # Build lookup: for each (k1_val, k2_val, chain_val, target_byte),
    # which OP_A operations produce a result that can satisfy the chain?
    # 
    # We need: F_A(0, k1) = a such that F_C(F_B(a, k2), chain) & 0xff = target
    
    for op_b_name, op_b_fn in OP_B_CANDIDATES[:8]:  # top 8 OP_B
        for op_c_name, op_c_fn in OP_C_CANDIDATES[:8]:  # top 8 OP_C
            # Pre-compute: for each (k1, k2, chain_lo, target), which OP_A ops work?
            # chain_lo = chain & 0xff (we don't know upper bits)
            
            # This is tricky because chain has upper 24 bits that propagate.
            # Instead, let me try a different approach: brute force all 8^6 = 262k
            # OP_A assignments with top 6 ops, but optimize by solving iteratively
            
            found_any = _solve_phase3_iterative(op_b_fn, op_c_fn)
            if found_any:
                return
    
    print("Phase 3: No solution found")


def _solve_phase3_iterative(op_b_fn, op_c_fn):
    """Iteratively find OP_A sub-ops by working through the chain.
    
    The chain starts at 0xa5 and depends on previous iteration results.
    Since we don't know the chain's upper 24 bits until we know OP_A,
    we need to solve all iterations simultaneously.
    
    Strategy: enumerate OP_A assignments for each unique key1 selector.
    """
    # Unique (key1_val) values: 0, 1, 2, 3, 4, 5, 6, 7 (all 8)
    # Each maps to a function F_A_k(v) = OP_A(0, v) where v = key1[i]
    # OP_A(0, k) for k in {0..7} gives 8 32-bit values.
    
    # Chain propagation:
    # chain[0] = 0xa5
    # chain[i+1] = OP_C(OP_B(OP_A(0, key1[i]), key2[i]), chain[i])
    
    # Constraint: chain[i+1] & 0xff = key3[i]  (low byte of result)
    
    # Since chain[i+1] is the full 32-bit output of OP_C, and chain[i] is
    # also 32-bit, the upper bits influence future iterations.
    
    # Key insight: if we solve and find that the low-byte constraint is all
    # we check, then upper bits of chain are determined by the ops themselves.
    
    # Let me try a simpler approach: enumerate all 8^8 = 16M OP_A sub-op
    # assignments using just {xor, add, or} = 3 ops, i.e., 3^8 = 6561 combos.
    
    simple_ops = [
        ("xor", op32_xor),
        ("add", op32_add),
        ("or", op32_or),
        ("pass_rs2", op32_pass_rs2),
        ("sub", op32_sub),
    ]
    
    solved = 0
    for sub_op_indices in product(range(len(simple_ops)), repeat=8):
        op_a_subs = [simple_ops[idx][1] for idx in sub_op_indices]
        
        ok, chains = test_op_set(op_a_subs, op_b_fn, op_c_fn)
        if ok:
            names = [simple_ops[idx][0] for idx in sub_op_indices]
            solved += 1
            print(f"\n!!! SOLUTION #{solved} !!!")
            print(f"  OP_A sub-ops (key1=0..7): {names}")
            print(f"  OP_B: {op_b_fn.__name__}")
            print(f"  OP_C: {op_c_fn.__name__}")
            print(f"  Chain values:")
            for i, c in enumerate(chains):
                print(f"    chain[{i}] = 0x{c:08x}")
            
            # Check if the final chain value or any chain value gives a flag
            _check_flag(chains)
    
    if solved == 0:
        print(f"  No solution for OP_B={op_b_fn.__name__}, OP_C={op_c_fn.__name__}")
    else:
        print(f"\n  Found {solved} solution(s) for this (OP_B, OP_C) pair")
        return True
    return False


def _check_flag(chains):
    """Try various flag derivations from chain values."""
    if not chains:
        return
    
    final_chain = chains[-1]
    all_chains_lo = [c & 0xff for c in chains[1:]]  # 16 byte values
    
    # Option 1: final chain value as hex flag
    print(f"  Final chain: 0x{final_chain:08x}")
    
    # Option 2: XOR chain bytes with text
    if len(all_chains_lo) == 16:
        xored = bytes([all_chains_lo[i] ^ text[i] for i in range(16)])
        print(f"  Chain_lo XOR text: {xored}")
        
        # Option 3: XOR chain bytes with key3
        xored_k3 = bytes([all_chains_lo[i] ^ key3[i] for i in range(16)])
        print(f"  Chain_lo XOR key3: {xored_k3}")
        
        # Option 4: chain bytes as ASCII
        try:
            as_str = bytes(all_chains_lo).decode('ascii')
            print(f"  Chain_lo as ASCII: {as_str}")
        except:
            pass


if __name__ == "__main__":
    main()
