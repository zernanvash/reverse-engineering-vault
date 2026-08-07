#!/usr/bin/env python3
"""
Exhaustive search: Test ALL possible byte operations for OP_A and OP_B.
Operations can be: arithmetic, bitwise, rotate, or key-as-selector for S-box.
"""
import itertools

key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
Y = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def ROL(x, n): return ((x << (n & 7)) | (x >> (8 - (n & 7)))) & 0xFF
def ROR(x, n): return ((x >> (n & 7)) | (x << (8 - (n & 7)))) & 0xFF

# ---- Define all candidate operations ----
# Each op: (name, function) where function(byte_input, key_byte) -> byte_output
ops = {}

# Simple arithmetic/bitwise
ops['ADD'] = lambda a, k: (a + k) & 0xFF
ops['SUB'] = lambda a, k: (a - k) & 0xFF
ops['XOR'] = lambda a, k: (a ^ k) & 0xFF
ops['AND'] = lambda a, k: (a & k) & 0xFF
ops['OR']  = lambda a, k: (a | k) & 0xFF
ops['PASS']= lambda a, k: a & 0xFF

# NOT and NEG (ignore k, still OK)
ops['NOT'] = lambda a, k: (~a) & 0xFF
ops['NEG'] = lambda a, k: (-a) & 0xFF

# Rotates (k as rotation amount)
ops['ROL'] = lambda a, k: ROL(a, k)
ops['ROR'] = lambda a, k: ROR(a, k)

# Key selects nibble-swap pattern
# k in 0-7: swap bits within byte in various ways
ops['SWAP4']= lambda a, k: ((a & 0x0F) << 4 | (a & 0xF0) >> 4) & 0xFF  # nibble swap, independent of k
ops['REV']  = lambda a, k: int(bin(a)[2:].zfill(8)[::-1], 2)  # bit reverse, independent of k

# Multiplication/division-like
ops['MUL']  = lambda a, k: (a * k) & 0xFF
ops['MULH'] = lambda a, k: ((a * k) >> 8) & 0xFF  # high byte of multiply

# GF(256) or linear ops: a XOR (k * something)
ops['XMUL'] = lambda a, k: (a ^ (k * 0x1B)) & 0xFF  # AES-style xtime variant
ops['MUL4'] = lambda a, k: (a * 4 + k) & 0xFF
ops['XADD'] = lambda a, k: (a ^ (a >> 1) ^ k) & 0xFF

# Bit-diffusion ops
ops['BFLIP']= lambda a, k: ((a & 0x55) << 1 | (a & 0xAA) >> 1) & 0xFF  # swap adjacent bits
ops['BFLIP2']=lambda a, k: ((a & 0x33) << 2 | (a & 0xCC) >> 2) & 0xFF  # swap bit pairs
ops['GRAY'] = lambda a, k: (a ^ (a >> 1)) & 0xFF  # Gray code

# Key as operation selector: 8 sub-ops selected by bits of k
def make_key_selector_ops():
    """If key selects from a set of operations, we have 8 possible meanings of k=0..7"""
    result = {}
    for sel in range(8):
        def make_fn(sub_ops, sel=sel):
            return lambda a, k: sub_ops[k & 7](a, sub_ops.index)
        pass
    return result

# Try all pairs
print("=" * 80)
print("EXHAUSTIVE OP PAIR SEARCH")
print("=" * 80)

# Known flag bytes
KNOWN = {0: ord('H'), 1: ord('T'), 2: ord('B'), 3: ord('{'), 15: ord('}')}

op_names = list(ops.keys())
print(f"\nTesting {len(op_names)} operations, {len(op_names)**2} pairs ({len(op_names)**2 * 5} equations)")
print()

working_pairs = {}
for op_a_name in op_names:
    for op_b_name in op_names:
        op_a = ops[op_a_name]
        op_b = ops[op_b_name]
        
        works = []
        for pos in [0, 1, 2, 3, 15]:
            flag_byte = KNOWN[pos]
            k1 = key1[pos] & 7
            k2 = key2[pos]
            target = Y[pos]
            
            try:
                intermediate = op_a(flag_byte, k1)
                result = op_b(intermediate, k2)
            except:
                continue
            
            if result == target:
                works.append(pos)
        
        if len(works) >= 3:
            working_pairs[(op_a_name, op_b_name)] = works
            print(f"  {op_a_name:8s} + {op_b_name:8s}: works for {works}")

print(f"\nFound {len(working_pairs)} pairs covering >= 3 known positions")
print()

# Now try more complex models
print("=" * 80)
print("KEY-AS-SELECTOR MODELS (key1[i]&7 selects which operation OP_A uses)")
print("=" * 80)

# Model: OP_A has 8 different ops depending on key value
# OP_B always uses the same op
# Since key1[0]=3, key1[1]=7, key1[2]=1, key1[3]=5, key1[15]=0
# Each position uses a different OP_A sub-operation
# We need: for each position, which OP_A op converts flag->intermediate, 
# and a SINGLE OP_B op that converts intermediate->Y

for op_b_name in op_names:
    op_b = ops[op_b_name]
    
    # For each position, find which OP_A ops work (with this OP_B)
    pos_valid_ops = {}
    for pos in [0, 1, 2, 3, 15]:
        flag_byte = KNOWN[pos]
        k1 = key1[pos] & 7
        k2 = key2[pos]
        target = Y[pos]
        
        valid_a_ops = []
        for op_a_name in op_names:
            op_a = ops[op_a_name]
            try:
                intermediate = op_a(flag_byte, k1)
                result = op_b(intermediate, k2)
            except:
                continue
            if result == target:
                valid_a_ops.append(op_a_name)
        
        if not valid_a_ops:
            break
        pos_valid_ops[pos] = valid_a_ops
    
    if len(pos_valid_ops) == 5:
        print(f"\nOP_B = {op_b_name:8s}: All 5 positions have valid OP_A ops")
        for pos in sorted(pos_valid_ops.keys()):
            print(f"  Position {pos} (key1={key1[pos]}): {pos_valid_ops[pos]}")

# Now reverse: OP_A is fixed, OP_B has 8 sub-ops selected by key2
print()
print("=" * 80)
print("OP_B KEY-AS-SELECTOR: key2[i] selects which operation OP_B uses")
print("=" * 80)

for op_a_name in op_names:
    op_a = ops[op_a_name]
    
    pos_valid_b_ops = {}
    for pos in [0, 1, 2, 3, 15]:
        flag_byte = KNOWN[pos]
        k1 = key1[pos] & 7
        k2 = key2[pos]
        target = Y[pos]
        
        valid_b_ops = []
        for op_b_name in op_names:
            op_b = ops[op_b_name]
            try:
                intermediate = op_a(flag_byte, k1)
                result = op_b(intermediate, k2)
            except:
                continue
            if result == target:
                valid_b_ops.append((op_b_name, intermediate))
        
        if not valid_b_ops:
            break
        pos_valid_b_ops[pos] = valid_b_ops
    
    if len(pos_valid_b_ops) == 5:
        print(f"\nOP_A = {op_a_name:8s}: All 5 positions have valid OP_B ops")
        for pos in sorted(pos_valid_b_ops.keys()):
            print(f"  Position {pos} (key2={key2[pos]}): {[(name, hex(interm)) for name, interm in pos_valid_b_ops[pos]]}")
