#!/usr/bin/env python3
"""Correct Disassembler for the_cinder_engine VM bytecode."""

import sys
from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    print(f"Loaded ROM bytecode: {len(rom_bytes)} bytes")
    
    lines = []
    pc = 0
    while pc < len(rom_bytes):
        if pc + 4 > len(rom_bytes):
            break
            
        b0 = rom_bytes[pc]
        b1 = rom_bytes[pc + 1]
        b2 = rom_bytes[pc + 2]
        op = rom_bytes[pc + 3]
        
        imm16 = (b0 | (b1 << 8))
        if b1 & 0x80:
            simm16 = imm16 - 0x10000
        else:
            simm16 = imm16
            
        rD = (b2 >> 4) & 0xf
        rA = b2 & 0xf
        rB = b0 & 0xf
        
        mnemonic = "UNKNOWN"
        args = ""
        
        if op == 0x00:
            mnemonic = "HALT"
        elif op == 0x11:
            mnemonic = "MOV"
            args = f"r{rD}, r{rA}"
        elif op == 0x3a:
            mnemonic = "MOVI"
            args = f"r{rD}, 0x{imm16:04x}"
        elif op == 0x7c:
            mnemonic = "ADD"
            args = f"r{rD}, r{rA}, r{rB}"
        elif op == 0x7d:
            mnemonic = "SUB"
            args = f"r{rD}, r{rA}, r{rB}"
        elif op == 0x80:
            mnemonic = "ADDI"
            args = f"r{rD}, r{rA}, 0x{imm16:04x}"
        elif op == 0x29:
            mnemonic = "RORI"
            args = f"r{rD}, r{rA}, 0x{((-imm16)&0x1f):x}"
        elif op == 0x2a:
            mnemonic = "ROR"
            args = f"r{rD}, r{rA}, r{rB}"
        elif op == 0x2b:
            mnemonic = "SHL"
            args = f"r{rD}, r{rA}, 0x{b0 & 0x1f}"
        elif op == 0x2c:
            mnemonic = "SHR"
            args = f"r{rD}, r{rA}, 0x{b0 & 0x1f}"
        elif op == 0x52:
            mnemonic = "XOR"
            args = f"r{rD}, r{rA}, r{rB}"
        elif op == 0x53:
            mnemonic = "AND"
            args = f"r{rD}, r{rA}, r{rB}"
        elif op == 0x54:
            mnemonic = "OR"
            args = f"r{rD}, r{rA}, r{rB}"
        elif op == 0x6b:
            mnemonic = "MUL"
            args = f"r{rD}, r{rA}, r{rB}"
        elif op == 0x90:
            mnemonic = "CMP_EQ"
            args = f"r{rA}, r{rB}"
        elif op == 0xa0:
            mnemonic = "JMP"
            target_pc = pc + 4 + simm16
            args = f"0x{target_pc:04x}"
        elif op == 0xa1:
            mnemonic = "JNZ"
            target_pc = pc + 4 + simm16
            args = f"0x{target_pc:04x}"
        elif op == 0xa2:
            mnemonic = "JZ"
            target_pc = pc + 4 + simm16
            args = f"0x{target_pc:04x}"
        elif op == 0xc4:
            mnemonic = "LOADB"
            args = f"r{rD}, [r{rA} + 0x{imm16:04x}]"
        elif op == 0xc5:
            mnemonic = "STOREB"
            args = f"[r{rA} + 0x{imm16:04x}], r{rD}"
        elif op == 0xc6:
            mnemonic = "READ_ROM"
            args = f"r{rD}, ROM[r{rA} + 0x{imm16:04x}]"
        elif op == 0xe0:
            mnemonic = "IN_BYTE"
            args = f"r{rD}"
        elif op == 0xe1:
            mnemonic = "OUT_BYTE"
            args = f"r{rA}"
        else:
            mnemonic = f"OP_0x{op:02x}"
            args = f"b0=0x{b0:02x}, b1=0x{b1:02x}, b2=0x{b2:02x}"

        line = f"0x{pc:04x}:  {mnemonic:<10} {args}"
        lines.append(line)
        pc += 4

    asm_out = "\n".join(lines)
    with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/artifacts/disassembly.asm', 'w') as f:
        f.write(asm_out)
        
    print(f"Correct Disassembly complete. Written {len(lines)} instructions to artifacts/disassembly.asm.")

if __name__ == "__main__":
    main()
