#!/usr/bin/env python3
"""
Fast per-position brute-force solver for first-mark.elf.
Tests each flag byte independently by computing OP_B(OP_A(byte, key1[i]), key2[i]) == Y[i].
"""
import itertools

# Data arrays
key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
text = list(b' keep your steel')

# Y stream from OP_C inversion
Y = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def apply(op, a, b):
    if op == 'PASS':  return a & 0xFF
    if op == 'XOR':   return (a ^ b) & 0xFF
    if op == 'ADD':   return (a + b) & 0xFF
    if op == 'SUB':   return (a - b) & 0xFF
    if op == 'AND':   return (a & b) & 0xFF
    if op == 'OR':    return (a | b) & 0xFF
    if op == 'MUL':   return (a * b) & 0xFF
    if op == 'ROL':   return ((a << (b & 7)) | (a >> (8 - (b & 7)))) & 0xFF
    if op == 'ROR':   return ((a >> (b & 7)) | (a << (8 - (b & 7)))) & 0xFF
    if op == 'NOT':   return (~a) & 0xFF
    if op == 'NEG':   return (-a) & 0xFF
    if op == 'XOR_K1': return (a ^ (b & 7)) & 0xFF  # XOR with key1[i]&7
    if op == 'XOR_TXT': return (a ^ text[b & 0xF]) & 0xFF  # XOR with text[b & 15]
    if op == 'XOR_TXT_SEL': return (a ^ text[b & 7]) & 0xFF  # XOR with text[b & 7]
    return a & 0xFF

def test_model(op_a, op_b, operand_a_type='key1', operand_b_type='key2'):
    """Test a model. Returns list of candidate flags if exactly 1 per position, else None."""
    flag_candidates = []
    
    for i in range(16):
        target = Y[i]
        
        # Determine operands
        if operand_a_type == 'key1':
            op_a_opr = key1[i]
        elif operand_a_type == 'key1_and_7':
            op_a_opr = key1[i] & 7
        elif operand_a_type == 'text_key1':
            op_a_opr = text[key1[i] & 7]
        elif operand_a_type == 'text_i':
            op_a_opr = text[i]
        else:
            op_a_opr = key1[i] & 7
        
        if operand_b_type == 'key2':
            op_b_opr = key2[i]
        elif operand_b_type == 'key2_and_7':
            op_b_opr = key2[i] & 7
        elif operand_b_type == 'text_key2':
            op_b_opr = text[key2[i] & 7]
        elif operand_b_type == 'text_i':
            op_b_opr = text[i]
        else:
            op_b_opr = key2[i]
        
        candidates = []
        for test_byte in range(256):
            interm = apply(op_a, test_byte, op_a_opr)
            result = apply(op_b, interm, op_b_opr)
            if result == target:
                candidates.append(test_byte)
        
        flag_candidates.append(candidates)
    
    # Check if exactly one candidate per position
    if all(len(c) == 1 for c in flag_candidates):
        flag_bytes = bytes([c[0] for c in flag_candidates])
        return flag_bytes, flag_candidates
    # Check if some positions have multiple but we can find valid combination
    elif all(len(c) >= 1 for c in flag_candidates):
        # Only try if total combinations aren't too many
        total = 1
        for c in flag_candidates:
            total *= len(c)
        if total <= 1024 and total > 1:
            for combo in itertools.product(*flag_candidates):
                fb = bytes(combo)
                if fb.startswith(b'HTB{') and all(32 <= b < 127 for b in fb):
                    return fb, flag_candidates
        # Return partial info
        return None, flag_candidates
    else:
        return None, flag_candidates


def main():
    print("=" * 80)
    print("FIRST-MARK FAST BRUTE-FORCE SOLVER")
    print("=" * 80)
    
    # Operation sets to test
    simple_ops = ['PASS', 'XOR', 'ADD', 'SUB', 'AND', 'OR']
    all_ops = ['PASS', 'XOR', 'ADD', 'SUB', 'AND', 'OR', 'MUL', 'ROL', 'ROR', 'NOT', 'NEG']
    
    # Operand types
    op_a_operand_types = ['key1_and_7', 'key1', 'text_key1', 'text_i']
    op_b_operand_types = ['key2', 'key2_and_7', 'text_key2', 'text_i']
    
    found = []
    
    for op_a in simple_ops:
        for op_b in simple_ops:
            for op_a_opr in op_a_operand_types:
                for op_b_opr in op_b_operand_types:
                    flag, candidates = test_model(op_a, op_b, op_a_opr, op_b_opr)
                    if flag:
                        label = f"OP_A={op_a}({op_a_opr}) OP_B={op_b}({op_b_opr})"
                        fp = all(32 <= b < 127 for b in flag)
                        htb = flag.startswith(b'HTB{')
                        
                        print(f"\n[FOUND] {label}")
                        print(f"  Flag: {flag}")
                        print(f"  Printable: {fp}, HTB: {htb}")
                        
                        if fp and htb:
                            found.append((flag, op_a, op_b, op_a_opr, op_b_opr))
    
    # Also test with extended ops
    print("\n" + "-" * 80)
    print("Testing extended operations...")
    print("-" * 80)
    
    for op_a in all_ops:
        for op_b in all_ops:
            flag, candidates = test_model(op_a, op_b, 'key1_and_7', 'key2')
            if flag:
                label = f"OP_A={op_a}(key1_and_7) OP_B={op_b}(key2)"
                fp = all(32 <= b < 127 for b in flag)
                htb = flag.startswith(b'HTB{')
                
                print(f"\n[FOUND] {label}")
                print(f"  Flag: {flag}")
                print(f"  Printable: {fp}, HTB: {htb}")
                
                if fp and htb:
                    found.append((flag, op_a, op_b, 'key1_and_7', 'key2'))
    
    # Report results
    print("\n" + "=" * 80)
    if found:
        print("SOLVED!")
        for flag, op_a, op_b, a_opr, b_opr in found:
            print(f"  Flag: {flag.decode('latin-1', errors='replace')}")
            print(f"  Model: OP_A={op_a}({a_opr}), OP_B={op_b}({b_opr})")
        
        # Save first valid flag
        flag_bytes, _, _, _, _ = found[0]
        flag_str = flag_bytes.decode('latin-1', errors='replace')
        with open('/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/flag.txt', 'w') as f:
            f.write(flag_str)
        print(f"\nSaved to flag.txt: {flag_str}")
    else:
        print("NO SOLVING MODEL FOUND")
        print()
        print("Let's check what the Y[i] values break down as per-position targets:")
        print(f"Y = {[hex(x) for x in Y]}")
        print()
        print("For each position, Y[i] is the required output of OP_B(OP_A(flag[i], key1[i]), key2[i])")
        print()
        
        # Show per-position details for XOR model
        print("Example: OP_A=XOR, OP_B=XOR with key1_and_7 / key2 operands:")
        for i in range(16):
            fb = Y[i] ^ (key1[i] & 7) ^ key2[i]
            c = chr(fb) if 32 <= fb < 127 else '.'
            print(f"  [{i:2d}] Y={Y[i]:#04x} k1&7={key1[i]&7:#04x} k2={key2[i]:#04x} -> flag={fb:#04x} '{c}'")
        
        print()
        print("With text[key1[i]&7] as OP_A operand, key2 as OP_B operand, both XOR:")
        for i in range(16):
            fb = Y[i] ^ text[key1[i] & 7] ^ key2[i]
            c = chr(fb) if 32 <= fb < 127 else '.'
            print(f"  [{i:2d}] Y={Y[i]:#04x} txt[{key1[i]&7}]={text[key1[i]&7]:#04x} k2={key2[i]:#04x} -> flag={fb:#04x} '{c}'")
        

if __name__ == '__main__':
    main()
