#!/usr/bin/env python3
"""
Solver 09 — Company Fields Lead Analysis & Verification
Target: /home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf

This script tests whether the standard RISC-V OP (0x33) field decodings
(ADD, SLL, ADD, MUL) or literal field interpretations for the 4 custom words
(0x00b5050b, 0x00b5150b, 0x00c5052b, 0x02d5002b) produce a valid flag.
"""

import sys

def main():
    KEY1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
    KEY2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
    KEY3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59, 0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
    
    # Authoritative Rune 3 inversion:
    # out = a0 ^ state ^ carry, next_carry = old_a0 & state, next_state = out
    # Target KEY3 stream produces unique required Rune 3 input stream:
    a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
    
    print("=== Testing Standard 0x33 (OP) Field Decodings ===")
    print("OP_A (0x00b5050b -> ADD a0, a0, a1)")
    print("OP_B (0x00b5150b -> SLL a0, a0, a1)")
    print("OP_C (0x00c5052b -> ADD a0, a0, a2)")
    print("OP_D (0x02d5002b -> MUL zero, a0, a3)")
    print()

    # 1. Test standard ADD + SLL for OP_A + OP_B against required a0_in_c
    print("--- 1. Testing Standard ADD (OP_A) + SLL (OP_B) ---")
    sll_possible = True
    for i in range(16):
        k1 = KEY1[i] & 7
        k2 = KEY2[i]
        target = a0_in_c[i]
        valid_inputs = []
        for inp in range(256):
            res_a = (inp + k1) & 0xff
            res_b = (res_a << k2) & 0xff
            if res_b == target:
                valid_inputs.append(inp)
        print(f"Iter {i:2d}: k1={k1}, k2={k2}, target={hex(target)} -> {len(valid_inputs)} candidates")
        if len(valid_inputs) == 0:
            sll_possible = False
            print(f"  [-] IMPOSSIBLE at iter {i}: target {hex(target)} (bin {bin(target)}) cannot be formed by (x << {k2}) & 0xff")

    print(f"Standard ADD + SLL model viable: {sll_possible}")
    print()

    # 2. Exhaustive test of all standard 8-bit ALU operation pairs for OP_A and OP_B
    print("--- 2. Exhaustive Search over 8-bit ALU Operation Pairs ---")
    def add(x, y): return (x + y) & 0xff
    def sub(x, y): return (x - y) & 0xff
    def rsub(x, y): return (y - x) & 0xff
    def xor(x, y): return x ^ y
    def sll(x, y): return (x << (y & 7)) & 0xff
    def srl(x, y): return (x >> (y & 7)) & 0xff
    def rol(x, y): return ((x << (y & 7)) | (x >> (8 - (y & 7)))) & 0xff
    def ror(x, y): return ((x >> (y & 7)) | (x << (8 - (y & 7)))) & 0xff
    def mul(x, y): return (x * y) & 0xff

    ops = {'ADD': add, 'SUB': sub, 'RSUB': rsub, 'XOR': xor, 'SLL': sll, 'SRL': srl, 'ROL': rol, 'ROR': ror, 'MUL': mul}

    valid_models = []
    for nameA, opA in ops.items():
        for nameB, opB in ops.items():
            printable_per_pos = []
            for i in range(16):
                k1 = KEY1[i] & 7
                k2 = KEY2[i]
                target = a0_in_c[i]
                printable = [f for f in range(32, 127) if opB(opA(f, k1), k2) == target]
                printable_per_pos.append(printable)
            if all(len(p) > 0 for p in printable_per_pos):
                valid_models.append((nameA, nameB))

    print(f"ALU op pairs producing printable flag candidates across all 16 bytes: {len(valid_models)}")
    if len(valid_models) == 0:
        print("[-] CONCLUSION: No standard 8-bit ALU operation pair produces a printable flag string.")
        print("[-] Field encodings alone do not establish a working model without external hardware spec.")

if __name__ == '__main__':
    main()
