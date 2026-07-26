#!/usr/bin/env python3
"""Exact S-Box + Parity Solver for the_cinder_engine."""

import z3
from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    # S-Box table is at ROM offset 0x10c4
    sbox_table = rom_bytes[0x10c4 : 0x10c4 + 256]
    print(f"Loaded S-Box table: {len(sbox_table)} bytes from ROM offset 0x10c4.")
    
    # Create inverse S-Box map: sbox_val -> input_byte
    inv_sbox = {}
    for idx, val in enumerate(sbox_table):
        inv_sbox[val] = idx
    print(f"Inverse S-Box mapping built: {len(inv_sbox)} unique entries.")
    
    # 32 symbolic substituted bytes sub_bytes[0..31]
    s = z3.Solver()
    
    sub_bytes = [z3.BitVec(f"sub_{i}", 8) for i in range(32)]
    
    # 32 input bytes flag[0..31]
    input_syms = [z3.BitVec(f"flag_{i}", 8) for i in range(32)]
    
    # Map input_syms to sub_bytes using S-Box
    for i in range(32):
        # input_syms[i] in printable ASCII range 32..126
        s.add(input_syms[i] >= 32, input_syms[i] <= 126)
        
        # sub_bytes[i] = ROM[0x10c4 + input_syms[i]]
        sbox_expr = z3.BitVecVal(sbox_table[0], 8)
        for idx in range(1, 256):
            sbox_expr = z3.If(input_syms[i] == idx, z3.BitVecVal(sbox_table[idx], 8), sbox_expr)
        s.add(sub_bytes[i] == sbox_expr)

    # Flag format: HTB{...}
    s.add(input_syms[0] == ord('H'))
    s.add(input_syms[1] == ord('T'))
    s.add(input_syms[2] == ord('B'))
    s.add(input_syms[3] == ord('{'))
    s.add(input_syms[31] == ord('}'))
    
    # Trace the 32 parity equations starting at PC=0x0070
    regs = [z3.BitVecVal(0, 32) for _ in range(16)]
    mem = [z3.BitVecVal(0, 8) for _ in range(256)]
    
    # Populate memory[0..31] with sub_bytes[0..31]
    for i in range(32):
        mem[i] = sub_bytes[i]
        
    pc = 0x0070
    step_count = 0
    
    print("Tracing parity check equations from PC=0x0070 to PC=0x1070...")
    
    while pc < 0x1070:
        step_count += 1
        
        b0 = rom_bytes[pc]
        b1 = rom_bytes[pc + 1]
        b2 = rom_bytes[pc + 2]
        op = rom_bytes[pc + 3]
        
        imm16 = b0 | (b1 << 8)
        rD = (b2 >> 4) & 0xf
        rA = b2 & 0xf
        rB = b0 & 0xf
        
        if op == 0x11: # MOV
            regs[rD] = regs[rA]
        elif op == 0x3a: # MOVI
            regs[rD] = z3.BitVecVal(imm16, 32)
        elif op == 0x7c: # ADD
            regs[rD] = regs[rA] + regs[rB]
        elif op == 0x7d: # SUB
            regs[rD] = regs[rA] - regs[rB]
        elif op == 0x80: # ADDI
            regs[rD] = regs[rA] + z3.BitVecVal(imm16, 32)
        elif op == 0x52: # XOR
            regs[rD] = regs[rA] ^ regs[rB]
        elif op == 0x53: # AND
            regs[rD] = regs[rA] & regs[rB]
        elif op == 0x54: # OR
            regs[rD] = regs[rA] | regs[rB]
        elif op == 0xc4: # LOADB
            addr = (regs[rA] + imm16)
            addr_val = z3.simplify(addr).as_long() & 0xff
            regs[rD] = z3.ZeroExt(24, mem[addr_val])
        elif op == 0xc5: # STOREB
            addr = (regs[rA] + imm16)
            addr_val = z3.simplify(addr).as_long() & 0xff
            mem[addr_val] = z3.Extract(7, 0, regs[rD])
            
        pc += 4

    # The 32 parity equations stored at mem[0x80 .. 0x9f] must all equal 0!
    print("Adding parity checks (mem[0x80..0x9f] == 0) to Z3...")
    for check_i in range(32):
        s.add(mem[0x80 + check_i] == 0)
        
    print("Solving Z3 system for the_cinder_engine flag...")
    if s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(input_syms[i]).as_long() for i in range(32)]).decode('ascii')
        print("\n==========================================")
        print(f"SUCCESS! FLAG FOUND: {flag_str}")
        print("==========================================")
        with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/flag.txt', 'w') as f:
            f.write(flag_str)
    else:
        print("Z3 solver returned UNSAT!")

if __name__ == "__main__":
    main()
