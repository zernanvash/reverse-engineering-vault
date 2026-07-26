#!/usr/bin/env python3
"""Exact 9-round SPN inversion using Z3 with the extracted 32 linear parity equations."""

import z3
from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    # 1. S-Box table at ROM offset 0x10c4 (256 bytes)
    sbox_table = rom_bytes[0x10c4 : 0x10c4 + 256]
    inv_sbox = {val: idx for idx, val in enumerate(sbox_table)}
    
    # 2. Extract linear dependencies for rows 0..31
    pc = 0x0070
    regs = [set() for _ in range(16)]
    mem = [set() for _ in range(256)]
    for i in range(32):
        mem[i] = {i}
        
    stores = {}
    while pc < 0x1070:
        b0 = rom_bytes[pc]
        b1 = rom_bytes[pc + 1]
        b2 = rom_bytes[pc + 2]
        op = rom_bytes[pc + 3]
        
        imm16 = b0 | (b1 << 8)
        rD = (b2 >> 4) & 0xf
        rA = b2 & 0xf
        rB = b0 & 0xf
        
        if op == 0x11: # MOV
            regs[rD] = regs[rA].copy()
        elif op == 0x3a: # MOVI
            regs[rD] = set()
        elif op == 0x52: # XOR
            regs[rD] = regs[rA] ^ regs[rB]
        elif op == 0xc4: # LOADB
            addr = imm16 & 0xff
            regs[rD] = mem[addr].copy()
        elif op == 0xc5: # STOREB
            addr = imm16 & 0xff
            mem[addr] = regs[rD].copy()
            if 0x80 <= addr <= 0x9f:
                stores[addr - 0x80] = sorted(list(regs[rD]))
        pc += 4

    # 3. Target ciphertext at ROM offset 0x12e4 (32 bytes)
    target_ciphertext = list(rom_bytes[0x12e4 : 0x12e4 + 32])
    
    # 4. 9 Round Keys at 0x11c4 + r * 32
    round_keys = [list(rom_bytes[0x11c4 + r * 32 : 0x11c4 + (r + 1) * 32]) for r in range(9)]
    
    # Solve each round in Z3
    state = list(target_ciphertext)
    
    for r in reversed(range(9)):
        rk = round_keys[r]
        
        # Step 1: Invert M using Z3
        s = z3.Solver()
        prev_sbox_out = [z3.BitVec(f"prev_{i}", 8) for i in range(32)]
        
        for j in range(32):
            deps = stores[j]
            # state[j] = XOR sum of prev_sbox_out[dep]
            xor_expr = z3.BitVecVal(0, 8)
            for d in deps:
                xor_expr = xor_expr ^ prev_sbox_out[d]
            s.add(xor_expr == z3.BitVecVal(state[j], 8))
            
        if s.check() != z3.sat:
            print(f"ERROR: Round {r} matrix inversion UNSAT!")
            return
            
        m = s.model()
        prev_sbox_vals = [m.eval(prev_sbox_out[i]).as_long() for i in range(32)]
        
        # Step 2: Invert S-Box and XOR key
        prev_state = []
        for i in range(32):
            un_sbox = inv_sbox[prev_sbox_vals[i]]
            un_key = un_sbox ^ rk[i]
            prev_state.append(un_key)
            
        state = prev_state
        print(f"After reversing Round {r}: {bytes(state)}")

    flag_bytes = bytes(state)
    flag_str = flag_bytes.decode('ascii', errors='ignore')
    
    print("\n========================================================")
    print(f"SUCCESS! FLAG FOUND: {flag_str}")
    print("========================================================")
    
    with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/flag.txt', 'w') as f:
        f.write(flag_str)

if __name__ == "__main__":
    main()
