#!/usr/bin/env python3
"""
Test chain-dependent operations where OP_A and OP_B can access chain (a2)
as a hidden 3rd operand. This explains why standard 2-operand ops fail.
"""
import itertools

key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
Y = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def ROL(x, n): return ((x << (n & 7)) | (x >> (8 - (n & 7)))) & 0xFF
def ROR(x, n): return ((x >> (n & 7)) | (x << (8 - (n & 7)))) & 0xFF

# Operation types: 
# 'base' ops take (a, key) -> result
# 'chain' ops take (a, key, chain) -> result
# Some chains: XOR with chain, ADD chain, SUB chain, ROL/ROR with chain-derived amount

# State: OP_A and OP_B may read AND write carry
# carry starts at 0, shared across all 4 ops

# Known flag prefix
KNOWN = {0: ord('H'), 1: ord('T'), 2: ord('B'), 3: ord('{'), 15: ord('}')}

def forward_verify(flag, op_a_func, op_b_func):
    """Full forward verification through all 4 ops."""
    state = 0xA5
    carry = 0
    for i in range(16):
        # OP_A
        a0 = op_a_func(flag[i], key1[i] & 7, state, carry)
        # OP_B  
        a0 = op_b_func(a0, key2[i], state, carry)
        # OP_C
        out = (a0 ^ state ^ carry) & 0xFF
        carry = (a0 & state) & 0xFF
        state = out
        if out != key3[i]:
            return False
    return True

def check_pos(pos, flag_byte, op_a, op_b):
    """Check if ops work for given position with given chain/carry."""
    k1 = key1[pos] & 7
    k2 = key2[pos]
    target = Y[pos]
    
    # We need op_b(op_a(flag, k1, chain, carry), k2, chain, carry) = target
    # But op_a and op_b may modify carry internally...
    # For position 0: chain=0xA5, carry=0
    
    # For now, don't track carry changes from OP_A/OP_B (they don't affect OP_B input directly)
    chain = 0xA5  # initial chain
    if pos > 0:
        chain = key3[pos-1]  # chain = previous OP_C output = key3[i-1]
    carry = 0  # initial carry (will be wrong for pos>0 due to carry accumulation)
    
    # Compute intermediate from OP_A (chain accessible)
    interm = op_a(flag_byte, k1, chain)
    # Compute result from OP_B
    result = op_b(interm, k2, chain)
    return result == target

print("=" * 80)
print("CHAIN-DEPENDENT OPERATION SEARCH")
print("=" * 80)

# Define operation shapes. Each is (name, func) where func(a, key, chain) -> result
OPS = {}

# Base ops: ignore chain
def make_base(base_func):
    return lambda a, k, c: base_func(a, k)

OPS['PASS'] = make_base(lambda a, k: a & 0xFF)
OPS['XOR']  = make_base(lambda a, k: (a ^ k) & 0xFF)
OPS['ADD']  = make_base(lambda a, k: (a + k) & 0xFF)  
OPS['SUB']  = make_base(lambda a, k: (a - k) & 0xFF)
OPS['AND']  = make_base(lambda a, k: (a & k) & 0xFF)
OPS['OR']   = make_base(lambda a, k: (a | k) & 0xFF)
OPS['NOT']  = make_base(lambda a, k: (~a) & 0xFF)
OPS['NEG']  = make_base(lambda a, k: (-a) & 0xFF)
OPS['ROL']  = make_base(lambda a, k: ROL(a, k))
OPS['ROR']  = make_base(lambda a, k: ROR(a, k))

# Chain-dependent ops:
# XOR with chain
OPS['XOR_CH'] = lambda a, k, c: (a ^ c) & 0xFF
# ADD chain
OPS['ADD_CH'] = lambda a, k, c: (a + c) & 0xFF
# SUB chain
OPS['SUB_CH'] = lambda a, k, c: (a - c) & 0xFF
# XOR with (key XOR chain)
OPS['XOR_KX'] = lambda a, k, c: (a ^ (k ^ c)) & 0xFF
# ROL by (k + chain) & 7
OPS['ROL_KC'] = lambda a, k, c: ROL(a, (k + c) & 7)
# ROR by (k + chain) & 7
OPS['ROR_KC'] = lambda a, k, c: ROR(a, (k + c) & 7)
# XOR key then XOR chain
OPS['XOR_K_C'] = lambda a, k, c: (a ^ k ^ c) & 0xFF
# (a OP k) then XOR chain  (for base ops)
for base_name in ['XOR', 'ADD', 'SUB', 'AND', 'OR']:
    base_fn = {'XOR': lambda a, k: a^k, 'ADD': lambda a, k: a+k, 
               'SUB': lambda a, k: a-k, 'AND': lambda a, k: a&k,
               'OR': lambda a, k: a|k}[base_name]
    OPS[f'{base_name}_XC'] = lambda a, k, c, _base_fn=base_fn: (_base_fn(a, k) ^ c) & 0xFF

# Try all op_a × op_b combinations  
print("\nPhase 1: Test all chain-dependent ops with known flag prefix bytes")
print("Chain at each position: pos 0 = 0xA5, pos 1..15 = key3[i-1]")
print()

op_names = list(OPS.keys())

for op_a_name in op_names:
    for op_b_name in op_names:
        op_a = OPS[op_a_name]
        op_b = OPS[op_b_name]
        
        works = []
        for pos in [0, 1, 2, 3, 15]:
            if check_pos(pos, KNOWN[pos], op_a, op_b):
                works.append(pos)
        
        if len(works) >= 4:  # At least 4 of 5 known positions
            print(f"  {op_a_name:12s} + {op_b_name:12s}: works for positions {works}")

# Focus: find ops that work for ALL 5 known positions
print("\nPhase 2: Ops working for ALL 5 known positions")
print()

full_works = []
for op_a_name in op_names:
    for op_b_name in op_names:
        op_a = OPS[op_a_name]
        op_b = OPS[op_b_name]
        
        all_ok = True
        for pos in [0, 1, 2, 3, 15]:
            if not check_pos(pos, KNOWN[pos], op_a, op_b):
                all_ok = False
                break
        
        if all_ok:
            full_works.append((op_a_name, op_b_name))
            print(f"  {op_a_name:12s} + {op_b_name:12s}: WORKS FOR ALL 5!")

if full_works:
    print(f"\nFound {len(full_works)} valid op pairs! Testing forward model...")
    print()
    
    for op_a_name, op_b_name in full_works:
        op_a = OPS[op_a_name]
        op_b = OPS[op_b_name]
        
        # Now reconstruct the full flag for ALL positions
        # For each position, find which byte value produces Y[i] through these ops
        flag_candidates = []
        for pos in range(16):
            k1 = key1[pos] & 7
            k2 = key2[pos]
            target = Y[pos]
            
            # chain at this position
            chain = 0xA5 if pos == 0 else key3[pos-1]
            
            candidates = []
            for test_byte in range(256):
                if op_b(op_a(test_byte, k1, chain), k2, chain) == target:
                    candidates.append(test_byte)
            
            if not candidates:
                print(f"  {op_a_name}+{op_b_name}: NO candidates at position {pos}!")
                break
            flag_candidates.append(candidates)
        
        if len(flag_candidates) == 16:
            # Check if exactly 1 candidate per position
            if all(len(c) == 1 for c in flag_candidates):
                flag_bytes = bytes([c[0] for c in flag_candidates])
                flag_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in flag_bytes)
                is_printable = all(32 <= b < 127 for b in flag_bytes)
                starts_htb = flag_bytes.startswith(b'HTB{')
                print(f"\n  >>> UNIQUE FLAG: {flag_str}")
                print(f"  >>> Hex: {flag_bytes.hex()}")
                print(f"  >>> Printable: {is_printable}, HTB: {starts_htb}")
                
                if is_printable and starts_htb:
                    print(f"  >>> *** VALID FLAG FOUND! ***")
                    
                    # Verify forward model
                    if forward_verify(flag_bytes, op_a, op_b):
                        print(f"  >>> Forward model VERIFIED!")
            else:
                # Multiple candidates, check if ANY form printable HTB{ flag
                total = 1
                for c in flag_candidates:
                    total *= len(c)
                if total <= 4096:
                    for combo in itertools.product(*flag_candidates):
                        fb = bytes(combo)
                        if fb.startswith(b'HTB{') and all(32 <= b < 127 for b in fb) and fb.endswith(b'}'):
                            flag_str = fb.decode('ascii', errors='replace')
                            if forward_verify(fb, op_a, op_b):
                                print(f"\n  >>> VALID FLAG: {flag_str} (from {op_a_name}+{op_b_name})")

else:
    print("No chain-dependent op pair works for all 5 known positions.")
    print("\nThis means the carry state matters for positions 1-3!")
    print("The carry after position 0 affects OP_A/OP_B at position 1.")
    
    # Test with carry tracking
    print("\nPhase 3: Track carry through OP_A/OP_B")
    print("Testing model: OP_A = OP_C formula (out=rs1^rs2^carry, carry=rs1&rs2)")
    print()
    
    # Model: CUSTOM-0 funct3=0 = same formula as CUSTOM-1 funct3=0
    # So OP_A uses: out = a0 ^ a1 ^ carry, carry = a0 & a1
    # where a0 = flag[i], a1 = key1[i]&7, carry = shared carry state
    
    def op_a_carry(flag_byte, k1, chain_internal=None):
        # OP_A: out = flag ^ k1 ^ carry, carry_new = flag & k1
        # carry is tracked externally
        return (flag_byte ^ k1) & 0xFF  # carry=0 for now
    
    # But carry needs to be tracked across calls...
    
    # Let me try: OP_A just does XOR (no carry involvement for the output)
    # but still modifies carry state: carry = a0 & rs2
    
    # Or: OP_A out = a0 ^ rs2 ^ carry_external (carry from OP_C chain)
    # This is the FULL OP_C formula applied at OP_A
    
    print("Model: OP_A uses OP_C formula with a1=key1 as rs2")
    print("  out = flag[i] ^ key1[i] ^ carry[i]")
    print("  carry[i+1] = flag[i] & key1[i] (separate from OP_C carry)")
    print()
    
    # With this model, the carry from OP_A affects NEXT OP_A, not OP_C
    # OP_C also has its own carry from flag->OP_C interaction
    
    # Actually this is getting really complex. Let's just test systematically.
    
    print("Testing: OP_A out = a0 ^ a1, then carry update from a0&a1")
    print("And OP_B is one of {XOR, ADD, SUB, ROL, ROR} with key2[i]")
    print()
    
    for op_b_name in ['XOR', 'ADD', 'SUB', 'ROL', 'ROR', 'NOT', 'PASS']:
        op_b = OPS[op_b_name]
        
        # Track OP_A carry separately
        op_a_carry = 0
        
        all_ok = True
        for pos in [0, 1, 2, 3]:
            flag_byte = KNOWN[pos]
            k1 = key1[pos] & 7
            k2 = key2[pos]
            
            # OP_A: out = flag ^ k1 ^ op_a_carry_prev
            # carry: op_a_carry_next = flag & k1
            interm = (flag_byte ^ k1 ^ op_a_carry) & 0xFF
            op_a_carry = (flag_byte & k1) & 0xFF
            
            # OP_B: result = op_b(intermediate, k2)
            result = op_b(interm, k2, 0)  # no chain dependency
            
            if result != Y[pos]:
                all_ok = False
                break
        
        if all_ok:
            print(f"  OP_A=OPC_formula OP_B={op_b:4s}: WORKS for 0-3!")
            # Reconstruct full flag
            # Need to track both carries
            flag_bytes = []
            op_a_carry = 0
            for pos in range(16):
                k1 = key1[pos] & 7
                k2 = key2[pos]
                target = Y[pos]
                
                # For each byte, search what flag value produces target
                found = None
                for test_byte in range(256):
                    interm = (test_byte ^ k1 ^ op_a_carry) & 0xFF
                    result = op_b(interm, k2, 0)
                    if result == target:
                        found = test_byte
                        break
                
                if found is not None:
                    flag_bytes.append(found)
                    op_a_carry = (found & k1) & 0xFF
                else:
                    break
            
            if len(flag_bytes) == 16:
                fb = bytes(flag_bytes)
                flag_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in fb)
                print(f"  Flag: {flag_str}")
                print(f"  Hex: {fb.hex()}")
