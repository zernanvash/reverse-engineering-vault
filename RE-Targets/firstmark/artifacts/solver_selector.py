#!/usr/bin/env python3
"""
Parameterized operation-selector solver for first-mark.elf.
Tests operation mapping hypotheses for OP_A and OP_B and performs forward verification.
"""
import os
import sys

# Data arrays at 0x200001f4+
key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
text = list(b' keep your steel')

# Derived Y stream (required input to OP_C / Rune 3)
Y = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

OPS = {
    'XOR': lambda a, b: (a ^ b) & 0xff,
    'ADD': lambda a, b: (a + b) & 0xff,
    'SUB': lambda a, b: (a - b) & 0xff,
    'AND': lambda a, b: (a & b) & 0xff,
    'OR':  lambda a, b: (a | b) & 0xff,
}

INVERSE_OPS = {
    'XOR': lambda y, operand: (y ^ operand) & 0xff,
    'ADD': lambda y, operand: (y - operand) & 0xff,
    'SUB': lambda y, operand: (y + operand) & 0xff,
}

def forward_verify(flag, op_a_table, op_b_name):
    state = 0xA5
    carry = 0
    g = OPS[op_b_name]
    for i in range(16):
        a0 = flag[i]
        sel_a = key1[i] & 7
        op_a_func = OPS[op_a_table[sel_a]]
        a0 = op_a_func(a0, text[sel_a])  # OP_A
        
        sel_b = key2[i] & 7
        a0 = g(a0, text[8 + sel_b])       # OP_B
        
        out = (a0 ^ state ^ carry) & 0xff  # OP_C
        carry_new = (a0 & state) & 0xff
        state = out
        carry = carry_new
        if out != key3[i]:
            return False
    return True

def main():
    print("=== First-Mark Operation Selector Solver ===")
    
    # Flag candidates
    candidates = {
        'text_ref': text,
        'Y_stream': Y,
        'key3_xor_text': [(key3[i] ^ text[i]) & 0xff for i in range(16)],
        'Y_xor_key1_key2': [(Y[i] ^ key1[i] ^ key2[i]) & 0xff for i in range(16)],
        'Y_xor_text': [(Y[i] ^ text[i]) & 0xff for i in range(16)],
    }
    
    solved = False
    winning_flag = None
    winning_mapping = None
    
    for cand_name, flag_cand in candidates.items():
        print(f"\nTesting Candidate: {cand_name}")
        
        for op_b_name, inv_op_b in INVERSE_OPS.items():
            # For each position i, determine target_intermediate
            target_intermediates = [inv_op_b(Y[i], text[8 + (key2[i] & 7)]) for i in range(16)]
            
            # Check for each selector 0..7 if a uniform OP_A exists
            op_a_table = {}
            possible_for_cand = True
            
            for sel in range(8):
                positions = [i for i in range(16) if (key1[i] & 7) == sel]
                valid_ops_for_sel = []
                
                for op_a_name, op_a_func in OPS.items():
                    op_matches = True
                    for pos in positions:
                        calc = op_a_func(flag_cand[pos], text[sel])
                        if calc != target_intermediates[pos]:
                            op_matches = False
                            break
                    if op_matches:
                        valid_ops_for_sel.append(op_a_name)
                
                if not valid_ops_for_sel:
                    possible_for_cand = False
                    break
                else:
                    op_a_table[sel] = valid_ops_for_sel[0] # Pick first consistent
            
            if possible_for_cand:
                print(f"  Found potential OP_B={op_b_name} with OP_A table={op_a_table}")
                # Mandatorily verify via forward model
                if forward_verify(flag_cand, op_a_table, op_b_name):
                    solved = True
                    winning_flag = bytes(flag_cand)
                    winning_mapping = (op_a_table, op_b_name)
                    print(f"  [SUCCESS] FORWARD VERIFICATION PASSED!")
                    print(f"  Flag: {winning_flag}")
                    break
                else:
                    print(f"  [FAIL] Forward verification failed.")
    
    if solved:
        print("\n================ SOLVED ================")
        print(f"Flag String: {winning_flag.decode('latin1', errors='replace')}")
        print(f"OP_A Table: {winning_mapping[0]}")
        print(f"OP_B Op: {winning_mapping[1]}")
        
        flag_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts/flag.txt'
        with open(flag_path, 'w') as f:
            f.write(winning_flag.decode('latin1', errors='replace'))
        print(f"Saved flag to {flag_path}")
    else:
        print("\n[RESULT] No candidate passed 16-position forward verification.")

if __name__ == '__main__':
    main()
