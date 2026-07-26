"""
Comprehensive solver for firstmark using cinderbound-style approach.
Tests all combinations of OP_A and OP_B (simple ops + position mixing)
to find printable ASCII flag.

B[i] (a0_in_c) = required OP_B output = OP_C^{-1}(key3[i], chain[i])
OP_C = out = a0 ^ state ^ carry; state = out; carry = old_a0 & state
"""

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]

# Compute B[i] (required OP_B output) by inverting OP_C
def compute_b_values():
    b_vals = []
    state = 0xa5
    carry = 0
    for i in range(16):
        # We need: out = a0 ^ state ^ carry = key3[i]
        # So: a0 = key3[i] ^ state ^ carry
        a0 = key3[i] ^ state ^ carry
        b_vals.append(a0)
        out = a0 ^ state ^ carry
        carry = a0 & state
        state = out
    return b_vals

b_targets = compute_b_values()
print(f"Required B values (a0_in_c): {[hex(x) for x in b_targets]}")
print(f"Target flag[0] should be 'H' = 0x48, 'T' = 0x54, 'B' = 0x42, '{{' = 0x7b")

# Try all combinations
def xor(a, b): return a ^ b
def add(a, b): return (a + b) & 0xff
def sub(a, b): return (a - b) & 0xff
def ror(a, b): return ((a >> (b & 7)) | (a << (8 - (b & 7)))) & 0xff
def rol(a, b): return ((a << (b & 7)) | (a >> (8 - (b & 7)))) & 0xff
def identity(a, b): return a

simple_ops = [xor, add, sub, identity]

def apply_position_mix(v, i, pattern):
    if pattern == 'cinderbound':
        return v ^ ((i * 13) & 0xff)
    elif pattern == 'cinderbound_add':
        return (v + ((i * 13) & 0xff)) & 0xff
    elif pattern == 'i_xor_7':
        return v ^ (i & 7)
    elif pattern == 'i_add':
        return (v + i) & 0xff
    elif pattern == 'none':
        return v
    return v

position_patterns = ['none', 'cinderbound', 'cinderbound_add', 'i_xor_7', 'i_add']

results = []

for op_a in simple_ops:
    for op_b in simple_ops:
        for pos_sel in [0, 1, 2]:  # 0=no pos, 1=pos on OP_A, 2=pos on OP_B
            for pos_pat in position_patterns:
                flag_candidate = []
                valid = True
                for i in range(16):
                    sel = key1[i] & 7
                    k2 = key2[i]
                    target_b = b_targets[i]
                    
                    # With position mixing:
                    if pos_sel == 0:
                        # B = OP_B(OP_A(flag[i], sel), k2)
                        # Flag unknown, we need to check if solution exists
                        pass
                    elif pos_sel == 1:
                        # B = OP_B(OP_A(flag[i] + pos[i], sel), k2)
                        pass
                    elif pos_sel == 2:
                        # B = OP_B(OP_A(flag[i], sel), k2 + pos[i])
                        pass

# New approach: try ALL possible 1-byte transforms and check if
# any produce printable HTB{ prefix

# For each position i, OP_A and OP_B together implement some function
# f_i(input_byte) = B_target[i] (where f_i depends on key1[i] and key2[i])
# If we assume both are standard operations, we can invert them.

# Try: OP_A(input, sel) = input OP_A_const(sel)
#      OP_B(val, k2) = val OP_B_const(k2)
# where OP_A_const and OP_B_const are from {XOR, ADD, SUB, ROL, ROR, identity}

op_consts = [
    ('xor', lambda a, b: a ^ b),
    ('add', lambda a, b: (a + b) & 0xff),
    ('sub', lambda a, b: (a - b) & 0xff),
    ('ror', lambda a, b: ((a >> (b & 7)) | (a << (8 - (b & 7)))) & 0xff),
    ('rol', lambda a, b: ((a << (b & 7)) | (a >> (8 - (b & 7)))) & 0xff),
]

print("\n=== Trying all (OP_A, OP_B) combinations ===")
for name_a, op_a_fn in op_consts:
    for name_b, op_b_fn in op_consts:
        flag = []
        valid = True
        for i in range(16):
            sel = key1[i] & 7
            k2 = key2[i]
            target_b = b_targets[i]
            
            # We need: OP_B(OP_A(flag[i], sel), k2) = target_b
            # OP_A(flag[i], sel) = inv_OP_B(target_b, k2)
            # flag[i] = inv_OP_A(inv_OP_B(target_b, k2), sel)
            
            # Invert OP_B
            b_input = None
            if name_b == 'xor':
                b_input = target_b ^ k2
            elif name_b == 'add':
                b_input = (target_b - k2) & 0xff
            elif name_b == 'sub':
                b_input = (target_b + k2) & 0xff
            elif name_b == 'ror':
                # ror(a, k2) = target_b -> a = rol(target_b, k2)
                b_input = ((target_b << (k2 & 7)) | (target_b >> (8 - (k2 & 7)))) & 0xff
            elif name_b == 'rol':
                # rol(a, k2) = target_b -> a = ror(target_b, k2)
                b_input = ((target_b >> (k2 & 7)) | (target_b << (8 - (k2 & 7)))) & 0xff
            
            if b_input is None:
                valid = False
                break
            
            # Invert OP_A
            inv_b_input = b_input
            flag_byte = None
            if name_a == 'xor':
                flag_byte = inv_b_input ^ sel
            elif name_a == 'add':
                flag_byte = (inv_b_input - sel) & 0xff
            elif name_a == 'sub':
                flag_byte = (inv_b_input + sel) & 0xff
            elif name_a == 'ror':
                flag_byte = ((inv_b_input << (sel & 7)) | (inv_b_input >> (8 - (sel & 7)))) & 0xff
            elif name_a == 'rol':
                flag_byte = ((inv_b_input >> (sel & 7)) | (inv_b_input << (8 - (sel & 7)))) & 0xff
            else:
                flag_byte = None
            
            if flag_byte is None:
                valid = False
                break
            flag.append(flag_byte)
        
        if valid:
            flag_str = bytes(flag)
            printable = all(32 <= b < 127 for b in flag)
            starts_with_htb = flag_str.startswith(b'HTB{')
            print(f"OP_A={name_a:5s} OP_B={name_b:5s}: flag={flag_str!r} printable={printable} HTB_prefix={starts_with_htb}")

# Also try cinderbound-style with position mixing
print("\n=== Trying cinderbound-style with position mixing ===")
for name_a, op_a_fn in op_consts:
    for name_b, op_b_fn in op_consts:
        for pos_name, pos_fn in [('cinder_pos', lambda i, v: v ^ ((i*13)&0xff)),
                                  ('none', lambda i, v: v)]:
            flag = []
            valid = True
            for i in range(16):
                sel = key1[i] & 7
                k2 = key2[i]
                target_b = b_targets[i]
                
                # Apply position debias
                unbiased_b = pos_fn(i, target_b)
                
                # Invert OP_B
                b_input = None
                if name_b == 'xor':
                    b_input = unbiased_b ^ k2
                elif name_b == 'add':
                    b_input = (unbiased_b - k2) & 0xff
                elif name_b == 'sub':
                    b_input = (unbiased_b + k2) & 0xff
                elif name_b == 'ror':
                    b_input = ((unbiased_b << (k2 & 7)) | (unbiased_b >> (8 - (k2 & 7)))) & 0xff
                elif name_b == 'rol':
                    b_input = ((unbiased_b >> (k2 & 7)) | (unbiased_b << (8 - (k2 & 7)))) & 0xff
                
                if b_input is None:
                    valid = False
                    break
                
                # Invert OP_A
                flag_byte = None
                if name_a == 'xor':
                    flag_byte = b_input ^ sel
                elif name_a == 'add':
                    flag_byte = (b_input - sel) & 0xff
                elif name_a == 'sub':
                    flag_byte = (b_input + sel) & 0xff
                elif name_a == 'ror':
                    flag_byte = ((b_input << (sel & 7)) | (b_input >> (8 - (sel & 7)))) & 0xff
                elif name_a == 'rol':
                    flag_byte = ((b_input >> (sel & 7)) | (b_input << (8 - (sel & 7)))) & 0xff
                else:
                    flag_byte = None
                
                if flag_byte is None:
                    valid = False
                    break
                flag.append(flag_byte)
            
            if valid:
                flag_str = bytes(flag)
                printable = all(32 <= b < 127 for b in flag)
                starts_with_htb = flag_str.startswith(b'HTB{')
                if printable or starts_with_htb:
                    print(f"A={name_a:5s} B={name_b:5s} pos={pos_name}: flag={flag_str!r} printable={printable} HTB={starts_with_htb}")

# Try OP_B as key-dependent (key2[i] selects OP_B mode like key1[i] selects OP_A mode)
print("\n=== Trying OP_B with key2[i] as function selector ===")
for name_a, op_a_fn in op_consts:
    for i in range(16):
        pass  # too complex, skip

# NEW: Try the EXACT cinderbound algorithm with firstmark's parameters
print("\n=== Trying exact cinderbound algorithm ===")
cinder_key = 0x5a  # cinderbound key
# XOR chain: result[i] = input[i] ^ key ^ ((i*13)&0xff); key = (key + result[i]) & 0xff
# With input=0: target[i] = 0 ^ key ^ ((i*13)&0xff) = key ^ ((i*13)&0xff)
# Generate what target would be for cinderbound with input=0
cb_target = []
ck = 0x5a
for i in range(16):
    t = 0 ^ ck ^ ((i * 13) & 0xff)
    cb_target.append(t)
    ck = (ck + t) & 0xff
print(f"Cinderbound targets with input=0: {[hex(x) for x in cb_target]}")
print(f"Firstmark key3:                    {[hex(x) for x in key3]}")

# Now try cinderbound style but with OP_C: result = OP_B(OP_A(input, sel), k2) OP_C chain
# If OP_B = XOR and OP_A = XOR:
# result = input ^ sel ^ k2
# Then: C[i] = result ^ chain ^ carry
# If carry = 0: C[i] = input ^ sel ^ k2 ^ chain
# For input=0: C[i] = sel ^ k2 ^ chain ... but we know OP_C is more complex

# What if the chain is NOT the same as the cinderbound-style key update?
# What if the challenge is: input[i] must satisfy some constraint with text[i]?

text = [ord(c) for c in " keep your steel"]  # " keep your steel"
print(f"\nText bytes: {[hex(t) for t in text]}")

# Check: is there a simple relationship between text, key3, and printable flag?
# Try: flag[i] = text[i] ^ key3[i] ^ something
print("\n=== Check relationships with text string ===")
for op_a_name, op_a_fn in [('xor', lambda a, b: a^b), ('add', lambda a,b:(a+b)&0xff), ('sub', lambda a,b:(a-b)&0xff)]:
    for op_b_name, op_b_fn in [('xor', lambda a, b: a^b), ('add', lambda a,b:(a+b)&0xff), ('sub', lambda a,b:(a-b)&0xff)]:
        flag = []
        valid = True
        for i in range(16):
            sel = key1[i] & 7
            k2 = key2[i]
            tb = b_targets[i]
            # flag -> op_a -> op_b -> tb
            # flag = op_a_inv(op_b_inv(tb, k2), sel)
            # ??? let's try: flag[i] somehow relates to text[i]
            pass

# Direct: try all possible single-byte operations between text[i] and flag[i]
print("\n=== Direct text-to-flag transforms ===")
import itertools
for op_name, op_fn in [('xor', lambda a, b: a ^ b), ('add', lambda a, b: (a + b) & 0xff), ('sub', lambda a, b: (a - b) & 0xff)]:
    for param in range(256):
        flag = [op_fn(t, param) for t in text]
        flag_str = bytes(flag)
        printable = all(32 <= b < 127 for b in flag)
        if flag_str.startswith(b'HTB{'):
            print(f"  {op_name} with 0x{param:02x}: {flag_str!r}")

# One more: try if the "4 marks" are combined via XOR/ADD
print("\n=== Combine all 4 marks ===")
key1_bytes = key1  # already bytes
key2_bytes = key2
for op1 in ['xor', 'add', 'sub']:
    for op2 in ['xor', 'add', 'sub']:
        for op3 in ['xor', 'add', 'sub']:
            flag = []
            for i in range(16):
                v = key3[i]
                if op3 == 'xor': v ^= text[i]
                elif op3 == 'add': v = (v + text[i]) & 0xff
                elif op3 == 'sub': v = (v - text[i]) & 0xff
                if op2 == 'xor': v ^= key2[i]
                elif op2 == 'add': v = (v + key2[i]) & 0xff
                elif op2 == 'sub': v = (v - key2[i]) & 0xff
                if op1 == 'xor': v ^= key1[i]
                elif op1 == 'add': v = (v + key1[i]) & 0xff
                elif op1 == 'sub': v = (v - key1[i]) & 0xff
                flag.append(v)
            flag_str = bytes(flag)
            printable = all(32 <= b < 127 for b in flag)
            if flag_str.startswith(b'HTB{'):
                print(f"  {op3}({op2}({op1}(key3, key1), key2), text): {flag_str!r}")

print("\nDone.")
