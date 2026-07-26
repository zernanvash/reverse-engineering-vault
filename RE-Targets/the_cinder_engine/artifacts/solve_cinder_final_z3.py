#!/usr/bin/env python3
"""
Full Bit-Level Emulator and Z3 Constraint Solver for the_cinder_engine.
Calculates the 32-byte flag by running the custom VM logic symbolically with Z3.
"""

import z3
from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    print(f"Loaded ROM bytecode: {len(rom_bytes)} bytes")
    
    s = z3.Solver()
    s.set("timeout", 120000)
    
    # 32 symbolic input bytes for flag
    input_syms = [z3.BitVec(f"flag_{i}", 8) for i in range(32)]
    
    # Standard CTF Flag format constraints: HTB{...}
    s.add(input_syms[0] == ord('H'))
    s.add(input_syms[1] == ord('T'))
    s.add(input_syms[2] == ord('B'))
    s.add(input_syms[3] == ord('{'))
    s.add(input_syms[31] == ord('}'))
    
    for i in range(4, 31):
        ch = input_syms[i]
        is_upper = z3.And(ch >= ord('A'), ch <= ord('Z'))
        is_lower = z3.And(ch >= ord('a'), ch <= ord('z'))
        is_digit = z3.And(ch >= ord('0'), ch <= ord('9'))
        is_sym = z3.Or(ch == ord('_'), ch == ord('-'), ch == ord('!'), ch == ord('?'))
        s.add(z3.Or(is_upper, is_lower, is_digit, is_sym))
        
    regs = [z3.BitVecVal(0, 32) for _ in range(16)]
    mem = [z3.BitVecVal(0, 8) for _ in range(256)]
    
    sbox_table = rom_bytes[0x10c4 : 0x10c4 + 256]
    
    bVar10 = False
    in_idx = 0
    pc = 0
    step_count = 0
    
    print("Tracing symbolic execution of custom VM bytecode...")
    
    while pc < len(rom_bytes):
        step_count += 1
        
        b0 = rom_bytes[pc]
        b1 = rom_bytes[pc + 1]
        b2 = rom_bytes[pc + 2]
        op = rom_bytes[pc + 3]
        
        imm16 = b0 | (b1 << 8)
        simm16 = imm16 - 0x10000 if (b1 & 0x80) else imm16
            
        rD = (b2 >> 4) & 0xf
        rA = b2 & 0xf
        rB = b0 & 0xf
        
        if op == 0x00: # HALT
            break
        elif op == 0x11: # MOV rD, rA
            regs[rD] = regs[rA]
        elif op == 0x3a: # MOVI rD, imm16
            regs[rD] = z3.BitVecVal(imm16, 32)
        elif op == 0x7c: # ADD rD, rA, rB
            regs[rD] = regs[rA] + regs[rB]
            bVar10 = False
        elif op == 0x7d: # SUB rD, rA, rB
            regs[rD] = regs[rA] - regs[rB]
            bVar10 = False
        elif op == 0x80: # ADDI rD, rA, imm16
            regs[rD] = regs[rA] + z3.BitVecVal(imm16, 32)
            bVar10 = False
        elif op == 0x2b: # SHL
            shift = (b0 & 0x1f)
            regs[rD] = regs[rA] << shift
            bVar10 = False
        elif op == 0x2c: # SHR
            shift = (b0 & 0x1f)
            regs[rD] = z3.LShR(regs[rA], shift)
            bVar10 = False
        elif op == 0x29: # RORI
            rot = (-imm16) & 0x1f
            regs[rD] = z3.RotateRight(regs[rA], rot)
            bVar10 = False
        elif op == 0x2a: # ROR
            rot = regs[rB] & 0x1f
            s_rot = z3.simplify(rot)
            if z3.is_bv_value(s_rot):
                regs[rD] = z3.RotateRight(regs[rA], s_rot.as_long())
            else:
                regs[rD] = z3.RotateRight(regs[rA], rot)
            bVar10 = False
        elif op == 0x52: # XOR
            regs[rD] = regs[rA] ^ regs[rB]
            bVar10 = False
        elif op == 0x53: # AND
            regs[rD] = regs[rA] & regs[rB]
            bVar10 = False
        elif op == 0x54: # OR
            regs[rD] = regs[rA] | regs[rB]
            bVar10 = False
        elif op == 0x6b: # MUL
            regs[rD] = regs[rA] * regs[rB]
            bVar10 = False
        elif op == 0x90: # CMP_EQ
            diff = z3.simplify(regs[rA] - regs[rB])
            if z3.is_bv_value(diff):
                bVar10 = (diff.as_long() == 0)
            else:
                bVar10 = False
        elif op == 0xa0: # JMP
            pc = pc + 4 + simm16
            continue
        elif op == 0xa1: # JNZ
            if bVar10:
                pc = pc + 4 + simm16
                continue
        elif op == 0xa2: # JZ
            if not bVar10:
                pc = pc + 4 + simm16
                continue
        elif op == 0xc4: # LOADB
            addr_expr = z3.simplify((regs[rA] + imm16) & 0xff)
            if z3.is_bv_value(addr_expr):
                regs[rD] = z3.ZeroExt(24, mem[addr_expr.as_long()])
            else:
                break
        elif op == 0xc5: # STOREB
            addr_expr = z3.simplify((regs[rA] + imm16) & 0xff)
            val = z3.Extract(7, 0, regs[rD])
            if z3.is_bv_value(addr_expr):
                mem[addr_expr.as_long()] = val
            else:
                break
        elif op == 0xc6: # READ_ROM
            base_addr = z3.simplify(regs[rA] + imm16)
            if z3.is_bv_value(base_addr):
                idx = base_addr.as_long() % len(rom_bytes)
                regs[rD] = z3.BitVecVal(rom_bytes[idx], 32)
            else:
                idx_8 = z3.Extract(7, 0, regs[rA])
                sbox_val = z3.BitVecVal(sbox_table[0], 8)
                for byte_idx in range(1, 256):
                    sbox_val = z3.If(idx_8 == byte_idx, z3.BitVecVal(sbox_table[byte_idx], 8), sbox_val)
                regs[rD] = z3.ZeroExt(24, sbox_val)
        elif op == 0xe0: # IN_BYTE
            if in_idx < 32:
                regs[rD] = z3.ZeroExt(24, input_syms[in_idx])
                in_idx += 1
            else:
                regs[rD] = z3.BitVecVal(0, 32)
        elif op == 0xe1: # OUT_BYTE
            pass
            
        pc += 4

    if pc == 0x1070:
        target_ciphertext = list(rom_bytes[0x12e4 : 0x12e4 + 32])
        for i in range(32):
            s.add(mem[i] == target_ciphertext[i])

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
