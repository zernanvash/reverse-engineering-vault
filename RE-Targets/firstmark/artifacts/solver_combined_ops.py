#!/usr/bin/env python3
"""
Test COMBINED operations where OP_A and OP_B are treated as one function
with full 32-bit RISC-V operations and carry interaction between ops.
Also test: operations where CUSTOM-0 maps to standard RV32I ALU ops.
"""
import itertools

key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
Y = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def ROL(x, n): return ((x << (n & 31)) | (x >> (32 - (n & 31)))) & 0xFFFFFFFF
def ROR(x, n): return ((x >> (n & 31)) | (x << (32 - (n & 31)))) & 0xFFFFFFFF
def ROL8(x, n): return ((x << (n & 7)) | (x >> (8 - (n & 7)))) & 0xFF
def ROR8(x, n): return ((x >> (n & 7)) | (x << (8 - (n & 7)))) & 0xFF

KNOWN = {0: ord('H'), 1: ord('T'), 2: ord('B'), 3: ord('{'), 15: ord('}')}

def check(op_a_fn, op_b_fn, label):
    """Check if op pair works for all known positions."""
    results = {}
    for pos in [0, 1, 2, 3, 15]:
        flag_byte = KNOWN[pos]
        k1 = key1[pos] & 7
        k2 = key2[pos]
        target = Y[pos]
        
        # 32-bit: extend to word
        flag_w = flag_byte
        
        try:
            interm = op_a_fn(flag_w, k1)
            result = op_b_fn(interm, k2)
        except:
            continue
        
        # Check lower 8 bits
        if (result & 0xFF) == target:
            results[pos] = hex(result)
    
    return results

print("=" * 80)
print("PHASE 1: CUSTOM-0 AS STANDARD RV32I ALU OPS")
print("funct3=0 -> ADD, funct3=1 -> ???")
print("=" * 80)

# Standard RV32I ALU ops (32-bit)
rv32i_ops = {
    'ADD': lambda a, b: (a + b) & 0xFFFFFFFF,
    'SUB': lambda a, b: (a - b) & 0xFFFFFFFF,
    'XOR': lambda a, b: (a ^ b) & 0xFFFFFFFF,
    'OR':  lambda a, b: (a | b) & 0xFFFFFFFF,
    'AND': lambda a, b: (a & b) & 0xFFFFFFFF,
    'SLL': lambda a, b: (a << (b & 31)) & 0xFFFFFFFF,
    'SRL': lambda a, b: (a >> (b & 31)) & 0xFFFFFFFF,
    'SRA': lambda a, b: ((a & 0xFFFFFFFF) >> (b & 31)) if b & 31 == 0 else ((a >> (b & 31)) | ((a >> 31) << (32 - (b & 31)))) & 0xFFFFFFFF,
}

# Actually SRA is sign-extend. Simpler: use bit-level
def SRA_32(x, sh):
    sh = sh & 31
    if sh == 0: return x & 0xFFFFFFFF
    return ((x >> sh) | (((x >> 31) & 1) << (32 - sh))) & 0xFFFFFFFF

rv32i_ops['SRA'] = SRA_32

# Test all pairs of standard ops
for op_a_name in rv32i_ops:
    for op_b_name in rv32i_ops:
        op_a = rv32i_ops[op_a_name]
        op_b = rv32i_ops[op_b_name]
        
        results = check(op_a, op_b, f"{op_a_name}+{op_b_name}")
        if len(results) >= 4:
            print(f"  {op_a_name:5s} + {op_b_name:5s}: works for {list(results.keys())}")

print()
print("=" * 80)
print("PHASE 2: CUSTOM-0 AS M EXTENSION OPS (MUL/MULH/DIV/REM)")
print("=" * 80)

mul_ops = {
    'MUL': lambda a, b: (a * b) & 0xFFFFFFFF,
    'MULH': lambda a, b: ((a * (b & 0xFFFFFFFF)) >> 32) & 0xFFFFFFFF,
    'MULHU': lambda a, b: ((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF)) >> 32,
    'MULHSU': lambda a, b: ((a * (b & 0xFFFFFFFF)) >> 32) & 0xFFFFFFFF,
    'DIV': lambda a, b: (a // b) & 0xFFFFFFFF if b != 0 else 0,
    'REM': lambda a, b: (a % b) & 0xFFFFFFFF if b != 0 else 0,
}

for op_a_name in mul_ops:
    for op_b_name in mul_ops:
        op_a = mul_ops[op_a_name]
        op_b = mul_ops[op_b_name]
        
        results = check(op_a, op_b, f"{op_a_name}+{op_b_name}")
        if len(results) >= 4:
            print(f"  {op_a_name:6s} + {op_b_name:6s}: works for {list(results.keys())}")

print()
print("=" * 80)
print("PHASE 3: OPS WITH CARRY PROPAGATION BETWEEN OP_A AND OP_B")
print("(carry flag persists from OP_A output to OP_B input)")
print("=" * 80)

# Model: 32-bit operations with carry
# OP_A computes (rs1 + rs2 + carry_in) -> rd, carry_out
# OP_B computes (rs1 - rs2 - carry_in) -> rd, carry_out  
# where carry_in from OP_A's carry_out

def check_with_carry(op_a_fn, op_b_fn, label):
    """Check with carry persistence."""
    carry = 0
    results = {}
    for pos in [0, 1, 2, 3, 15]:
        flag_byte = KNOWN[pos]
        k1 = key1[pos] & 7
        k2 = key2[pos]
        target = Y[pos]
        
        result_32, new_carry = op_a_fn(flag_byte, k1, carry)
        result_32, new_carry2 = op_b_fn(result_32, k2, new_carry)
        
        if (result_32 & 0xFF) == target:
            results[pos] = (hex(result_32), carry)
            carry = new_carry2
    
    return results

# Test carry operations
carry_ops = {
    'ADDC': lambda a, b, c: (a + b + c, 1 if (a + b + c) > 0xFFFFFFFF else 0),
    'SUBB': lambda a, b, c: (a - b - c, 1 if (a - b - c) < 0 else 0),
}

# Actually let me simplify
def ADD_carry(a, b, carry):
    result = a + b + (1 if carry else 0)
    new_carry = result > 0xFFFFFFFF
    return result & 0xFFFFFFFF, new_carry

def SUB_borrow(a, b, borrow):
    result = a - b - (1 if borrow else 0)
    new_borrow = result < 0
    return result & 0xFFFFFFFF, new_borrow

carry_ops2 = {
    'ADD': ADD_carry,
    'SUB': SUB_borrow,
    'ADC': lambda a, b, c: (a + b + (1 if c else 0), 1 if (a + (1 if c else 0) > 0xFFFFFFFF - b) else 0),
    'SBB': lambda a, b, c: (a - b - (1 if c else 0), 1 if a < b + (1 if c else 0) else 0),
}

for op_a_name in ['ADD', 'SUB']:
    for op_b_name in ['ADD', 'SUB']:
        def make_a(n):
            if n == 'ADD': return lambda a, b, c: ADD_carry(a, b, c)
            else: return lambda a, b, c: SUB_borrow(a, b, c)
        def make_b(n):
            if n == 'ADD': return lambda a, b, c: ADD_carry(a, b, c)
            else: return lambda a, b, c: SUB_borrow(a, b, c)
        
        results = check_with_carry(make_a(op_a_name), make_b(op_b_name), f"{op_a_name}+{op_b_name}")
        if len(results) >= 4:
            print(f"  {op_a_name}+carry + {op_b_name}+borrow: works for {list(results.keys())}")

print()
print("=" * 80)
print("PHASE 4: KEY AS FULL 7-BIT SHIFT AMOUNT (key1 NOT masked)")
print("key1 = [3,7,1,5,2,6,4,0,...] - unmasked values")
print("=" * 80)

key1_unmasked = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]

for op_a_name in ['SLL', 'SRL', 'SRA']:
    for op_b_name in ['XOR', 'ADD', 'SUB']:
        def make_op_a(n):
            if n == 'SLL': return lambda a, k: (a << k) & 0xFFFFFFFF
            elif n == 'SRL': return lambda a, k: (a >> k) & 0xFFFFFFFF
            else: return lambda a, k: SRA_32(a, k)
        def make_op_b(n):
            if n == 'XOR': return lambda a, k: (a ^ k) & 0xFF
            elif n == 'ADD': return lambda a, k: (a + k) & 0xFF
            else: return lambda a, k: (a - k) & 0xFF
        
        op_a = make_op_a(op_a_name)
        op_b = make_op_b(op_b_name)
        
        results = {}
        for pos in [0, 1, 2, 3, 15]:
            k1 = key1_unmasked[pos]  # NOT masked
            k2 = key2[pos]
            
            interm = op_a(KNOWN[pos], k1)
            result = op_b(interm, k2)
            if (result & 0xFF) == Y[pos]:
                results[pos] = hex(interm)
        
        if len(results) >= 4:
            print(f"  {op_a_name}+{op_b_name}: works for {list(results.keys())}")

print()
print("=" * 80)
print("PHASE 5: COMBINED FORMULA: result = f(flag, key1, key2)")
print("One combined function instead of two separate ops")
print("=" * 80)

# Manual enumeration
ops_combined_list = []

# (flag OP key1) OP key2 where OP is ADD, SUB, XOR, MUL, ROL, ROR, AND, OR
for op in ['ADD', 'SUB', 'XOR', 'MUL', 'AND', 'OR', 'ROL', 'ROR']:
    op_fn1 = {
        'ADD': lambda a, k: (a + k) & 0xFF,
        'SUB': lambda a, k: (a - k) & 0xFF,
        'XOR': lambda a, k: (a ^ k) & 0xFF,
        'MUL': lambda a, k: (a * k) & 0xFF,
        'AND': lambda a, k: (a & k) & 0xFF,
        'OR':  lambda a, k: (a | k) & 0xFF,
        'ROL': lambda a, k: ROL8(a, k),
        'ROR': lambda a, k: ROR8(a, k),
    }[op]
    for op2 in ['ADD', 'SUB', 'XOR', 'MUL', 'AND', 'OR', 'ROL', 'ROR']:
        op_fn2 = {
            'ADD': lambda a, k: (a + k) & 0xFF,
            'SUB': lambda a, k: (a - k) & 0xFF,
            'XOR': lambda a, k: (a ^ k) & 0xFF,
            'MUL': lambda a, k: (a * k) & 0xFF,
            'AND': lambda a, k: (a & k) & 0xFF,
            'OR':  lambda a, k: (a | k) & 0xFF,
            'ROL': lambda a, k: ROL8(a, k),
            'ROR': lambda a, k: ROR8(a, k),
        }[op2]
        
        results = {}
        for pos in [0, 1, 2, 3, 15]:
            flag_byte = KNOWN[pos]
            k1 = key1[pos] & 7
            k2 = key2[pos]
            
            result = op_fn2(op_fn1(flag_byte, k1), k2)
            if result == Y[pos]:
                results[pos] = hex(result)
        
        if len(results) >= 4:
            print(f"  ({flag} {op:4s} k1) {op2:4s} k2: works for {list(results.keys())}")

print()
print("=" * 80)
print("PHASE 6: (flag + k1 + k2) / (flag * k1) + k2 etc.")
print("=" * 80)

# Formulas with both keys in one expression
formulas = {
    'a+b+c': lambda a, k1, k2: (a + k1 + k2) & 0xFF,
    'a+b-c': lambda a, k1, k2: (a + k1 - k2) & 0xFF,
    'a-b+c': lambda a, k1, k2: (a - k1 + k2) & 0xFF,
    'a^b^c': lambda a, k1, k2: (a ^ k1 ^ k2) & 0xFF,
    'a*b+c': lambda a, k1, k2: (a * k1 + k2) & 0xFF,
    'a*b-c': lambda a, k1, k2: (a * k1 - k2) & 0xFF,
    '(a+b)*c': lambda a, k1, k2: ((a + k1) * k2) & 0xFF,
    '(a^b)*c': lambda a, k1, k2: ((a ^ k1) * k2) & 0xFF,
    '~(a+b+c)': lambda a, k1, k2: (~(a + k1 + k2)) & 0xFF,
    '~(a^b^c)': lambda a, k1, k2: (~(a ^ k1 ^ k2)) & 0xFF,
    'a ROLe k1 XOR k2': lambda a, k1, k2: (ROL8(a, k1) ^ k2) & 0xFF,
    'a ROR k1 XOR k2': lambda a, k1, k2: (ROR8(a, k1) ^ k2) & 0xFF,
    'a ROLe k1 ADD k2': lambda a, k1, k2: (ROL8(a, k1) + k2) & 0xFF,
    'a ROR k1 ADD k2': lambda a, k1, k2: (ROR8(a, k1) + k2) & 0xFF,
    '(a^k1) ROL k2': lambda a, k1, k2: ROL8(a ^ k1, k2),
    '(a^k1) ROR k2': lambda a, k1, k2: ROR8(a ^ k1, k2),
    '(a+k1) ROL k2': lambda a, k1, k2: ROL8((a + k1) & 0xFF, k2),
    '(a+k1) ROR k2': lambda a, k1, k2: ROR8((a + k1) & 0xFF, k2),
    'a ROLe k1 ROLe k2': lambda a, k1, k2: ROL8(ROL8(a, k1), k2),
    'a ROR k1 ROR k2': lambda a, k1, k2: ROR8(ROR8(a, k1), k2),
    'a ROLe k1 ROR k2': lambda a, k1, k2: ROR8(ROL8(a, k1), k2),
    'a ROR k1 ROLe k2': lambda a, k1, k2: ROL8(ROR8(a, k1), k2),
    'NOT(a^k1)^k2': lambda a, k1, k2: (~(a ^ k1) ^ k2) & 0xFF,
    'NOT(a+k1)+k2': lambda a, k1, k2: (~((a + k1) & 0xFF) + k2) & 0xFF,
    '(NOT a)^k1^k2': lambda a, k1, k2: ((~a) ^ k1 ^ k2) & 0xFF,
    '(a << k1) | (a >> k2)': lambda a, k1, k2: ((a << (k1 & 7)) | (a >> (k2 & 7))) & 0xFF,
    'a ^ (a<<k1) ^ (a>>k2)': lambda a, k1, k2: (a ^ (a << (k1 & 7)) ^ (a >> (k2 & 7))) & 0xFF,
    'a ^ ROL(a,k1)': lambda a, k1, k2: (a ^ ROL8(a, k1)) & 0xFF,
}

for name, fn in formulas.items():
    results = {}
    for pos in [0, 1, 2, 3, 15]:
        flag_byte = KNOWN[pos]
        k1 = key1[pos] & 7
        k2 = key2[pos]
        
        result = fn(flag_byte, k1, k2)
        if result == Y[pos]:
            results[pos] = hex(result)
    
    if len(results) >= 4:
        print(f"  {name:40s}: works for {list(results.keys())}")

print()
print("=" * 80)
print("PHASE 7: OPS INVOLVING CHAIN/STATE")
print("(key1[i], key2[i], chain[i] all used)")
print("=" * 80)

# Chain at each position
def get_chain(pos):
    if pos == 0:
        return 0xA5
    else:
        # chain = key3[pos-1] (state from previous OP_C)
        return key3[pos-1]

# Also track carry
def get_carry(pos):
    if pos == 0:
        return 0
    else:
        # carry = a0_hw_OP_C & state_OP_C
        # a0_for_OP_C = Y[pos-1], state = get_chain(pos)
        return (Y[pos-1] & get_chain(pos)) & 0xFF

chain_formulas = {
    'a+ch+k1': lambda a, k1, k2, ch: (a + ch + k1) & 0xFF,
    'a^ch^k1': lambda a, k1, k2, ch: (a ^ ch ^ k1) & 0xFF,
    '(a^ch)^k1': lambda a, k1, k2, ch: (a ^ ch ^ k1) & 0xFF,
    '(a+ch)^k1': lambda a, k1, k2, ch: ((a + ch) ^ k1) & 0xFF,
    'ROL(a, ch&7)^k1': lambda a, k1, k2, ch: (ROL8(a, ch & 7) ^ k1) & 0xFF,
    'ROR(a, ch&7)^k1': lambda a, k1, k2, ch: (ROR8(a, ch & 7) ^ k1) & 0xFF,
    '(a+ch)^(ch>>3)': lambda a, k1, k2, ch: ((a + ch) ^ (ch >> 3)) & 0xFF,
    # Two-step: OP_A involves chain, OP_B involves chain
    '((a^ch)^k1)+k2': lambda a, k1, k2, ch: ((a ^ ch ^ k1) + k2) & 0xFF,
    '((a^ch)^k1)^k2': lambda a, k1, k2, ch: (a ^ ch ^ k1 ^ k2) & 0xFF,
    '((a^ch)^k1)*k2': lambda a, k1, k2, ch: ((a ^ ch ^ k1) * k2) & 0xFF,
    '((a+ch)^k1)^k2': lambda a, k1, k2, ch: ((a + ch) ^ k1 ^ k2) & 0xFF,
    '((a+ch)^k1)+k2': lambda a, k1, k2, ch: ((a + ch) ^ k1 + k2) & 0xFF,
    '(a+ch+k1)^k2': lambda a, k1, k2, ch: (a + ch + k1 ^ k2) & 0xFF,
    '(a+ch+k1)+k2': lambda a, k1, k2, ch: (a + ch + k1 + k2) & 0xFF,
    '~(a+ch+k1)^k2': lambda a, k1, k2, ch: (~(a + ch + k1) ^ k2) & 0xFF,
    '~(a+ch+k1)+k2': lambda a, k1, k2, ch: (~(a + ch + k1) + k2) & 0xFF,
    '~(a^ch^k1)^k2': lambda a, k1, k2, ch: (~(a ^ ch ^ k1) ^ k2) & 0xFF,
}

for name, fn in chain_formulas.items():
    results = {}
    for pos in [0, 1, 2, 3, 15]:
        flag_byte = KNOWN[pos]
        k1 = key1[pos] & 7
        k2 = key2[pos]
        ch = get_chain(pos)
        
        if name == '~(a+ch+k1)^k2':
            pass
        
        result = fn(flag_byte, k1, k2, ch)
        if result == Y[pos]:
            results[pos] = hex(result)
    
    if len(results) >= 4:
        print(f"  {name:40s}: works for {list(results.keys())}")

# Also with carry
print()
print("=" * 80)
print("PHASE 8: OPS WITH CARRY + CHAIN + KEY1 + KEY2")
print("=" * 80)

for name, fn in chain_formulas.items():
    results = {}
    for pos in [0, 1, 2, 3, 15]:
        flag_byte = KNOWN[pos]
        k1 = key1[pos] & 7
        k2 = key2[pos]
        ch = get_chain(pos)
        ca = get_carry(pos)
        
        result = fn(flag_byte, k1 ^ ca, k2 ^ ca, ch)  # try modifying keys with carry
        if result == Y[pos]:
            results[pos] = hex(result)
    
    if len(results) >= 4:
        print(f"  {name:40s} (k1^carry): works for {list(results.keys())}")

print()
print("=" * 80)
print("PHASE 9: Linear equations solver - try GF arithmetic")
print("Y[i] = a*flag[i] + b*k1[i] + c*k2[i] + d mod 256")
print("=" * 80)

# For position 0: Y=0xB4, flag=0x48, k1=3, k2=3
# For position 1: Y=0xCF, flag=0x54, k1=7, k2=7 (k2[1]=2 in hex)
# Solve linear equation: Y = (a*flag + b*k1 + c*k2 + d) mod 256

# With 5 equations and 4 unknowns, check if consistent
for a in range(1, 256, 2):  # odd = invertible mod 256
    for b in range(256):
        for c in range(256):
            # Solve for d from position 0
            d = (Y[0] - a*KNOWN[0] - b*key1[0] - c*key2[0]) & 0xFF
            
            consistent = True
            for pos in [1, 2, 3, 15]:
                expected = (a*KNOWN[pos] + b*key1[pos] + c*key2[pos] + d) & 0xFF
                if expected != Y[pos]:
                    consistent = False
                    break
            
            if consistent:
                print(f"  Y = {a}*flag + {b}*k1 + {c}*k2 + {d} (mod 256)")

print()
print("=" * 80)
print("PHASE 10: Try flag as ' keep your steel' with chain-dependent ops")
print("=" * 80)

keep_steel = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f, 0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]

for name, fn in chain_formulas.items():
    # Full 16-position check: if ops with this name produce key3 from keep_steel
    state = 0xA5
    carry = 0
    all_ok = True
    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        ch = state
        ca = carry
        
        # OP_A + OP_B combined result
        a0 = fn(keep_steel[i], k1, k2, ch)
        
        # OP_C
        out = (a0 ^ state ^ carry) & 0xFF
        carry = (a0 & state) & 0xFF
        state = out
        
        if out != key3[i]:
            all_ok = False
            break
    
    if all_ok:
        print(f"  {name:40s}: ' keep your steel' IS THE FLAG!")
