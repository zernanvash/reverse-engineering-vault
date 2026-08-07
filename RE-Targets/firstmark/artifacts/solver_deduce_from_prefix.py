#!/usr/bin/env python3
"""
Deduce OP_A and OP_B operations from the known HTB{ flag prefix.
If the flag is HTB{...} (semi-readable), we know bytes 0-3 are 'H','T','B','{'
and byte 15 is '}'. Use these constraints to find operations that work.
"""
import itertools

key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
text = list(b' keep your steel')

# Y stream from OP_C inversion (UNIQUELY determined, non-negotiable)
Y = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def ROL(x, n):
    return ((x << (n & 7)) | (x >> (8 - (n & 7)))) & 0xFF

def ROR(x, n):
    return ((x >> (n & 7)) | (x << (8 - (n & 7)))) & 0xFF

# Operation definitions: (name, forward_func, needs_key)
def op_xor(a, k): return (a ^ k) & 0xFF
def op_add(a, k): return (a + k) & 0xFF
def op_sub(a, k): return (a - k) & 0xFF
def op_and(a, k): return (a & k) & 0xFF
def op_or(a, k): return (a | k) & 0xFF
def op_rol(a, k): return ((a << (k & 7)) | (a >> (8 - (k & 7)))) & 0xFF
def op_ror(a, k): return ((a >> (k & 7)) | (a << (8 - (k & 7)))) & 0xFF
def op_not(a, k): return (~a) & 0xFF
def op_neg(a, k): return (-a) & 0xFF
def op_pass(a, k): return a & 0xFF

# Each operation takes (value, key) and returns transformed value
OPS = {
    'XOR': op_xor, 'ADD': op_add, 'SUB': op_sub,
    'AND': op_and, 'OR': op_or,
    'ROL': op_rol, 'ROR': op_ror,
    'NOT': op_not, 'NEG': op_neg,
    'PASS': op_pass,
}

# Known flag bytes (HTB{...})
KNOWN = {
    0: ord('H'),  # 'H'
    1: ord('T'),  # 'T'
    2: ord('B'),  # 'B'
    3: ord('{'),  # '{'
    15: ord('}'), # '}'
}

print("=" * 80)
print("PHASE 1: Find which op pairs work for known flag bytes")
print("=" * 80)

valid_ops = {}  # (op_a_name, op_b_name) -> list of positions where it works

for op_a_name in OPS:
    for op_b_name in OPS:
        op_a = OPS[op_a_name]
        op_b = OPS[op_b_name]
        
        valid_positions = []
        for pos in [0, 1, 2, 3, 15]:
            flag_byte = KNOWN[pos]
            k1 = key1[pos] & 7
            k2 = key2[pos]
            
            intermediate = op_a(flag_byte, k1)
            result = op_b(intermediate, k2)
            
            if result == Y[pos]:
                valid_positions.append(pos)
        
        if len(valid_positions) >= 1:
            valid_ops[(op_a_name, op_b_name)] = valid_positions
            print(f"  {op_a_name:4s} + {op_b_name:4s}: works for positions {valid_positions}")

# Find ops that work for ALL known positions (0,1,2,3,15)
print("\n" + "=" * 80)
print("PHASE 2: Ops that work for ALL known prefix bytes")
print("=" * 80)

working_all = []
for (op_a_name, op_b_name), positions in valid_ops.items():
    if set(positions) == {0, 1, 2, 3, 15}:
        working_all.append((op_a_name, op_b_name))
        print(f"  {op_a_name:4s} + {op_b_name:4s}: WORKS for ALL 5 known positions!")

if not working_all:
    print("  NO single op pair works for all 5 known positions.")
    print("  Trying: op pairs that work for positions 0,1,2,3 (first 4 bytes)...")
    for (op_a_name, op_b_name), positions in valid_ops.items():
        if set(positions) >= {0, 1, 2, 3}:
            working_all.append((op_a_name, op_b_name))
            print(f"  {op_a_name:4s} + {op_b_name:4s}: works for positions {positions}")

if not working_all:
    print("  NO single op pair works for positions 0-3 either.")
    print("  This means OP_A or OP_B is POSITION-DEPENDENT (per-position operation selection).")
    
    # Try: at each position, find which ops work
    print("\n" + "=" * 80)
    print("PHASE 3: Per-position operation analysis")
    print("=" * 80)
    
    for pos in [0, 1, 2, 3, 15]:
        flag_byte = KNOWN[pos]
        k1 = key1[pos] & 7
        k2 = key2[pos]
        print(f"\n  Position {pos} (flag=0x{flag_byte:02x} '{chr(flag_byte)}', k1={k1}, k2={k2}, Y=0x{Y[pos]:02x}):")
        print(f"    OP_A ops that work with SOME OP_B:")
        
        for op_a_name in OPS:
            op_a = OPS[op_a_name]
            intermediate = op_a(flag_byte, k1)
            
            # Find which OP_B transforms intermediate to Y[pos]
            for op_b_name in OPS:
                op_b = OPS[op_b_name]
                result = op_b(intermediate, k2)
                if result == Y[pos]:
                    print(f"      {op_a_name:4s}(0x{flag_byte:02x}, {k1}) -> 0x{intermediate:02x}  then  {op_b_name:4s}(0x{intermediate:02x}, {k2}) -> 0x{result:02x}")

print("\n" + "=" * 80)
print("PHASE 4: Try combinations where OP_A is position-dependent")
print("         (key1[i]&7 selects which operation OP_A uses)")
print("=" * 80)

# For each position 0-3, find which (op_a, op_b) pairs work
pos_valid = {}
for pos in [0, 1, 2, 3]:
    flag_byte = KNOWN[pos]
    k1 = key1[pos] & 7
    k2 = key2[pos]
    valid = []
    for op_a_name in OPS:
        for op_b_name in OPS:
            if OPS[op_b_name](OPS[op_a_name](flag_byte, k1), k2) == Y[pos]:
                valid.append((op_a_name, op_b_name))
    pos_valid[pos] = valid
    print(f"  Position {pos}: {len(valid)} valid (op_a, op_b) pairs")
    # Group by op_a
    by_op_a = {}
    for a, b in valid:
        by_op_a.setdefault(a, []).append(b)
    for a, blist in by_op_a.items():
        print(f"    OP_A={a:4s}: OP_B in {set(blist)}")

# Find if there's a common OP_B across all positions (meaning OP_B is uniform)
common_op_b = set(OPS.keys())
for pos in [0, 1, 2, 3]:
    ops_at_pos = set(op_b for (op_a, op_b) in pos_valid[pos])
    common_op_b &= ops_at_pos

print(f"\n  OP_B ops that work at ALL positions 0-3: {common_op_b}")

if common_op_b:
    for ob in common_op_b:
        print(f"\n  Testing OP_B={ob}:")
        # For each position, find which OP_A works with this OP_B
        op_a_for_pos = {}
        for pos in [0, 1, 2, 3]:
            valid_a = []
            for op_a_name in OPS:
                if OPS[ob](OPS[op_a_name](KNOWN[pos], key1[pos] & 7), key2[pos]) == Y[pos]:
                    valid_a.append(op_a_name)
            op_a_for_pos[pos] = valid_a
            print(f"    Position {pos} ({chr(KNOWN[pos])}): OP_A in {valid_a}")
        
        # Group positions by key1[i]&7 selector value
        by_selector = {}
        for pos in [0, 1, 2, 3]:
            sel = key1[pos] & 7
            by_selector.setdefault(sel, []).append(pos)
        
        print(f"    Grouped by key1 selector:")
        for sel, positions in sorted(by_selector.items()):
            print(f"      sel={sel}: positions {positions}")
            # Find OP_A ops common to all positions with this selector
            common_a = set(OPS.keys())
            for pos in positions:
                valid_set = set()
                for op_a_name in OPS:
                    if OPS[ob](OPS[op_a_name](KNOWN[pos], key1[pos] & 7), key2[pos]) == Y[pos]:
                        valid_set.add(op_a_name)
                common_a &= valid_set
            print(f"        Common OP_A: {common_a}")

else:
    print("  No single OP_B works for all positions 0-3.")
