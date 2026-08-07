#!/usr/bin/env python3
"""
Test rotate-direction candidates and steganography for first-mark.elf.
"""
import struct
import sys

# Data arrays
key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
text = list(b' keep your steel')

# Y stream from OP_C inversion
Y = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def ROL(x, n):
    n = n & 7
    return ((x << n) | (x >> (8 - n))) & 0xFF

def ROR(x, n):
    n = n & 7
    return ((x >> n) | (x << (8 - n))) & 0xFF

def verify_flag(flag_bytes, op_a_name, op_b_name, label=""):
    """Forward-verify a flag through the full model."""
    state = 0xA5
    carry = 0
    
    for i in range(16):
        a0 = flag_bytes[i]
        
        if op_a_name == 'ROL':
            a0 = ROL(a0, key1[i] & 7)
        elif op_a_name == 'ROR':
            a0 = ROR(a0, key1[i] & 7)
        elif op_a_name == 'PASS':
            pass
        elif op_a_name == 'XOR':
            a0 = (a0 ^ (key1[i] & 7)) & 0xFF
        else:
            pass
        
        if op_b_name == 'ROL':
            a0 = ROL(a0, key2[i] & 7)
        elif op_b_name == 'ROR':
            a0 = ROR(a0, key2[i] & 7)
        elif op_b_name == 'PASS':
            pass
        elif op_b_name == 'XOR':
            a0 = (a0 ^ key2[i]) & 0xFF
        else:
            pass
        
        # OP_C: out = a0 ^ state ^ carry
        out = (a0 ^ state ^ carry) & 0xFF
        carry = (a0 & state) & 0xFF
        state = out
        
        if out != key3[i]:
            return False, i, out, key3[i]
    
    return True, -1, 0, 0


def printable(bs):
    return all(32 <= b < 127 for b in bs)

print("=" * 70)
print("ROTATE CANDIDATE VERIFICATION")
print("=" * 70)

# Candidate 1: ROL→ROR  (OP_A=ROL, OP_B=ROR)
cand1 = bytes([0xb4, 0xf9, 0x93, 0x7f, 0x79, 0x3b, 0x39, 0x3c, 
               0x20, 0x06, 0x94, 0x54, 0x88, 0x35, 0x4f, 0x9f])
cand1_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in cand1)

# Candidate 2: ROR→ROL  (OP_A=ROR, OP_B=ROL)
cand2 = bytes([0xbd, 0xe8, 0xa2, 0x3e, 0x43, 0x5f, 0x05, 0xe4, 
               0x2c, 0x86, 0x56, 0x03, 0x25, 0x5c, 0x5d, 0xff])
cand2_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in cand2)

print(f"\nCandidate 1 (ROL->ROR): {cand1.hex()}")
print(f"  ASCII: {cand1_str}")
print(f"  Printable: {printable(cand1)}")

print(f"\nCandidate 2 (ROR->ROL): {cand2.hex()}")
print(f"  ASCII: {cand2_str}")
print(f"  Printable: {printable(cand2)}")

# Verify both candidates with both operation orderings
for op_a, op_b, label in [
    ('ROL', 'ROR', 'Cand1 assumed OP_A=ROL, OP_B=ROR'),
    ('ROR', 'ROL', 'Cand1 assumed OP_A=ROR, OP_B=ROL'),
]:
    ok, pos, got, exp = verify_flag(cand1, op_a, op_b, label)
    if ok:
        print(f"\n>>> CANDIDATE 1 SOLVES with {label}!")
        # Format as flag
        flag_str = cand1.decode('latin-1', errors='replace')
        if flag_str.startswith('HTB{'):
            print(f">>> FLAG: {flag_str}")
    else:
        print(f"  {label}: FAIL at position {pos}: got 0x{got:02x}, expected 0x{exp:02x}")

for op_a, op_b, label in [
    ('ROL', 'ROR', 'Cand2 assumed OP_A=ROL, OP_B=ROR'),
    ('ROR', 'ROL', 'Cand2 assumed OP_A=ROR, OP_B=ROL'),
]:
    ok, pos, got, exp = verify_flag(cand2, op_a, op_b, label)
    if ok:
        print(f"\n>>> CANDIDATE 2 SOLVES with {label}!")
        flag_str = cand2.decode('latin-1', errors='replace')
        if flag_str.startswith('HTB{'):
            print(f">>> FLAG: {flag_str}")
    else:
        print(f"  {label}: FAIL at position {pos}: got 0x{got:02x}, expected 0x{exp:02x}")

# Now try: compute the flag from Y using ROL/ROR formula
# If Y = ROR(ROL(flag, k1), k2), then flag = ROR(ROL(Y, k2), k1)
print("\n" + "=" * 70)
print("COMPUTING FLAG FROM Y USING ROTATE MODELS")
print("=" * 70)

for label, op_a_name, op_b_name in [
    ('OP_A=ROL, OP_B=ROR', 'ROL', 'ROR'),
    ('OP_A=ROR, OP_B=ROL', 'ROR', 'ROL'),
]:
    computed = []
    for i in range(16):
        # Y = op_b(op_a(flag[i], k1), k2)
        # flag[i] = inv_op_a(inv_op_b(Y[i], k2), k1)
        if op_b_name == 'ROR':
            temp = ROL(Y[i], key2[i] & 7)
        elif op_b_name == 'ROL':
            temp = ROR(Y[i], key2[i] & 7)
        else:
            temp = Y[i]
        
        if op_a_name == 'ROL':
            flag_byte = ROR(temp, key1[i] & 7)
        elif op_a_name == 'ROR':
            flag_byte = ROL(temp, key1[i] & 7)
        else:
            flag_byte = temp
        
        computed.append(flag_byte)
    
    flag_bytes = bytes(computed)
    flag_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in flag_bytes)
    printable_flag = printable(flag_bytes)
    
    print(f"\n{label}:")
    print(f"  Hex: {flag_bytes.hex()}")
    print(f"  ASCII: {flag_str}")
    print(f"  Printable: {printable_flag}")
    
    # Verify through forward model
    ok, pos, got, exp = verify_flag(flag_bytes, op_a_name, op_b_name)
    if ok:
        print(f"  >>> FORWARD VERIFICATION PASSED!")
    else:
        print(f"  >>> FAIL at pos {pos}: got 0x{got:02x}, exp 0x{exp:02x}")

# Also try the simpler models we haven't fully explored
print("\n" + "=" * 70)
print("OP_A=ROL, OP_B=XOR and variations")
print("=" * 70)

for op_a_name in ['ROL', 'ROR']:
    for op_b_name in ['XOR', 'ADD', 'SUB']:
        computed = []
        for i in range(16):
            if op_b_name == 'XOR':
                temp = (Y[i] ^ (key2[i] & 7)) & 0xFF
            elif op_b_name == 'ADD':
                temp = (Y[i] - (key2[i] & 7)) & 0xFF
            elif op_b_name == 'SUB':
                temp = (Y[i] + (key2[i] & 7)) & 0xFF
            else:
                temp = Y[i]
            
            if op_a_name == 'ROL':
                flag_byte = ROR(temp, key1[i] & 7)
            elif op_a_name == 'ROR':
                flag_byte = ROL(temp, key1[i] & 7)
            else:
                flag_byte = temp
            
            computed.append(flag_byte)
        
        flag_bytes = bytes(computed)
        flag_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in flag_bytes)
        printable_flag = printable(flag_bytes)
        
        # Verify
        def simple_verify(fb):
            state = 0xA5
            carry = 0
            for i in range(16):
                a0 = fb[i]
                if op_a_name == 'ROL': a0 = ROL(a0, key1[i] & 7)
                elif op_a_name == 'ROR': a0 = ROR(a0, key1[i] & 7)
                if op_b_name == 'XOR': a0 = (a0 ^ (key2[i] & 7)) & 0xFF
                elif op_b_name == 'ADD': a0 = (a0 + (key2[i] & 7)) & 0xFF
                elif op_b_name == 'SUB': a0 = (a0 - (key2[i] & 7)) & 0xFF
                out = (a0 ^ state ^ carry) & 0xFF
                carry = (a0 & state) & 0xFF
                state = out
                if out != key3[i]: return False, i
            return True, -1
        
        ok, pos = simple_verify(flag_bytes)
        
        if printable_flag:
            print(f"  {op_a_name}+{op_b_name}: printable! Hex={flag_bytes.hex()} Ascii={flag_str} Verify={'OK' if ok else f'FAIL at {pos}'}")
            if ok:
                print(f"    >>> VALID FLAG!")
