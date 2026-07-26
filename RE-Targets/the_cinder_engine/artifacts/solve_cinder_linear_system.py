#!/usr/bin/env python3
"""Symbolic Z3 VM solver with accurate opcode decoding for the_cinder_engine."""

import sys
import z3
from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    print(f"Loaded ROM bytecode: {len(rom_bytes)} bytes")
    
    s = z3.Solver()
    s.set("timeout", 60000)
    
    # 32 symbolic input bytes for flag
    input_syms = [z3.BitVec(f"in_{i}", 8) for i in range(32)]
    
    # Standard CTF flag format: HTB{...}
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
    mem = z3.Array('mem', z3.BitVecSort(32), z3.BitVecSort(8))
    
    flag_cond = z3.BoolVal(True)
    in_idx = 0
    pc = 0
    step_count = 0
    max_steps = 200000
    
    print("Executing symbolic VM loop...")
    
    while pc < len(rom_bytes) and step_count < max_steps:
        step_count += 1
        b0 = rom_bytes[pc]
        b1 = rom_bytes[pc + 1]
        b2 = rom_bytes[pc + 2]
        op = rom_bytes[pc + 3]
        
        raw_val = (b0) | (b1 << 8) | (b2 << 16) | (op << 24)
        imm16 = (b0 | (b1 << 8))
        if b1 & 0x80:
            simm16 = imm16 - 0x10000
        else:
            simm16 = imm16
            
        rD = (b0 >> 4) & 0xf
        rA = b0 & 0xf
        rB = (b2 >> 4) & 0xf if (op in [0x7c, 0x7d, 0x52, 0x53, 0x54, 0x6b, 0x90]) else (b2 & 0xf)
        
        if op == 0x00: # HALT
            print(f"Reached HALT at PC=0x{pc:04x}")
            break
        elif op == 0x11: # MOV rD, rA
            regs[rD] = regs[rA]
        elif op == 0x3a: # MOVI rD, imm16
            regs[rD] = z3.BitVecVal(imm16, 32)
        elif op == 0x7c: # ADD rD, rA, rB
            regs[rD] = regs[rA] + regs[rB]
        elif op == 0x7d: # SUB rD, rA, rB
            regs[rD] = regs[rA] - regs[rB]
        elif op == 0x80: # ADDI rD, rA, imm16
            regs[rD] = regs[rA] + z3.BitVecVal(imm16, 32)
        elif op == 0x2b: # SHL
            shift = b2 & 0x1f
            regs[rD] = regs[rA] << shift
        elif op == 0x2c: # SHR
            shift = b2 & 0x1f
            regs[rD] = z3.LShR(regs[rA], shift)
        elif op == 0x29: # RORI
            rot = (~raw_val + 1) & 0x1f
            regs[rD] = z3.RotateRight(regs[rA], rot)
        elif op == 0x2a: # ROR
            rot = regs[rB] & 0x1f
            regs[rD] = z3.RotateRight(regs[rA], rot)
        elif op == 0x52: # XOR rD, rA, rB
            regs[rD] = regs[rA] ^ regs[rB]
        elif op == 0x53: # AND rD, rA, rB
            regs[rD] = regs[rA] & regs[rB]
        elif op == 0x54: # OR rD, rA, rB
            regs[rD] = regs[rA] | regs[rB]
        elif op == 0x6b: # MUL rD, rA, rB
            regs[rD] = regs[rA] * regs[rB]
        elif op == 0x90: # CMP_EQ rA, rB
            flag_cond = (regs[rA] == regs[rB])
        elif op == 0xa0: # JMP target
            pc = pc + 4 + simm16
            continue
        elif op == 0xa1: # JNZ target
            if z3.is_true(flag_cond):
                pc = pc + 4 + simm16
                continue
            elif z3.is_false(flag_cond):
                pass
            else:
                s.add(flag_cond)
                pc = pc + 4 + simm16
                continue
        elif op == 0xa2: # JZ target
            if z3.is_false(flag_cond):
                pc = pc + 4 + simm16
                continue
            elif z3.is_true(flag_cond):
                pass
            else:
                s.add(z3.Not(flag_cond))
                pc = pc + 4 + simm16
                continue
        elif op == 0xc4: # LOADB rD, [rA + imm16]
            addr_expr = (regs[rA] + imm16) & 0xffff
            regs[rD] = z3.ZeroExt(24, z3.Select(mem, addr_expr))
        elif op == 0xc5: # STOREB [rA + imm16], rD
            addr_expr = (regs[rA] + imm16) & 0xffff
            val = z3.Extract(7, 0, regs[rD])
            mem = z3.Store(mem, addr_expr, val)
        elif op == 0xc6: # READ_ROM rD, ROM[rA + imm16]
            addr_expr = (regs[rA] + imm16) % len(rom_bytes)
            if z3.is_bv_value(addr_expr):
                addr = addr_expr.as_long()
                regs[rD] = z3.BitVecVal(rom_bytes[addr], 32)
            else:
                rom_select = z3.BitVecVal(rom_bytes[0], 32)
                for r_i in range(1, len(rom_bytes)):
                    rom_select = z3.If(addr_expr == r_i, z3.BitVecVal(rom_bytes[r_i], 32), rom_select)
                regs[rD] = rom_select
        elif op == 0xe0: # IN_BYTE rD
            if in_idx < len(input_syms):
                regs[rD] = z3.ZeroExt(24, input_syms[in_idx])
                in_idx += 1
            else:
                regs[rD] = z3.BitVecVal(0, 32)
        elif op == 0xe1: # OUT_BYTE
            pass
            
        pc += 4

    print(f"Finished VM execution in {step_count} steps. Solving Z3 constraints...")
    if s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(input_syms[i]).as_long() for i in range(32)]).decode('ascii')
        print(f"\n==========================================")
        print(f"SUCCESS! FLAG FOUND: {flag_str}")
        print(f"==========================================")
        with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/flag.txt', 'w') as f:
            f.write(flag_str)
    else:
        print("Z3 solver returned UNSAT!")

if __name__ == "__main__":
    main()
