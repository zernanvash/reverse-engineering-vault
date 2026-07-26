#!/usr/bin/env python3
"""Debug linear matrix extraction for the_cinder_engine."""

from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    # Track which instructions write to STOREB [rA + 0x0080 .. 0x009f]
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
            addr = (imm16) & 0xff
            regs[rD] = mem[addr].copy()
        elif op == 0xc5: # STOREB
            addr = (imm16) & 0xff
            mem[addr] = regs[rD].copy()
            if 0x80 <= addr <= 0x9f:
                stores[addr - 0x80] = (pc, sorted(list(regs[rD])))
            elif addr < 32:
                # Modifying mem[0..31] during the round
                pass
                
        pc += 4

    print(f"Total stores to 0x80..0x9f recorded: {len(stores)}")
    for j in range(32):
        if j in stores:
            pc_val, deps = stores[j]
            print(f"  row {j:2d} @ PC 0x{pc_val:04x}: deps ({len(deps)} terms) = {deps}")
        else:
            print(f"  MISSING row {j:2d}!")

if __name__ == "__main__":
    main()
