#!/usr/bin/env python3
"""Symbolic Z3 execution engine for the_cinder_engine VM."""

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
    
    # 32 input bytes for the flag
    input_syms = [z3.BitVec(f"input_{i}", 8) for i in range(32)]
    
    # Flag format constraints: HTB{...}
    s.add(input_syms[0] == ord('H'))
    s.add(input_syms[1] == ord('T'))
    s.add(input_syms[2] == ord('B'))
    s.add(input_syms[3] == ord('{'))
    s.add(input_syms[31] == ord('}'))
    
    for i in range(4, 31):
        ch = input_syms[i]
        s.add(ch >= 32, ch <= 126)
        
    regs = [z3.BitVecVal(0, 32) for _ in range(16)]
    mem = [z3.BitVecVal(0, 8) for _ in range(65536)] # 64KB memory array
    
    flag_cond = z3.BoolVal(True)
    in_idx = 0
    pc = 0
    step_count = 0
    max_steps = 100000
    
    print("Starting Z3 symbolic VM execution...")
    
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
        rB = b2 & 0xf
        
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
            
        elif op == 0x2b: # SHL rD, rA, shift
            shift = b2 & 0x1f
            regs[rD] = regs[rA] << shift
            
        elif op == 0x2c: # SHR rD, rA, shift
            shift = b2 & 0x1f
            regs[rD] = z3.LShR(regs[rA], shift)
            
        elif op == 0x29: # RORI rD, rA, rot
            rot = (~raw_val + 1) & 0x1f
            regs[rD] = z3.RotateRight(regs[rA], rot)
            
        elif op == 0x2a: # ROR rD, rA, rB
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
            if z3.is_bv_value(addr_expr):
                addr = addr_expr.as_long()
                regs[rD] = z3.ZeroExt(24, mem[addr])
            else:
                # Select from memory array
                regs[rD] = z3.ZeroExt(24, mem[addr_expr])
                
        elif op == 0xc5: # STOREB [rA + imm16], rD
            addr_expr = (regs[rA] + imm16) & 0xffff
            val = z3.Extract(7, 0, regs[rD])
            if z3.is_bv_value(addr_expr):
                addr = addr_expr.as_long()
                mem[addr] = val
            else:
                # Store into memory array using z3 Store
                # Since mem is a Python list of BitVec(8), if addr is concrete:
                try:
                    addr = s.model().eval(addr_expr).as_long()
                    mem[addr] = val
                except:
                    print(f"Unresolvable symbolic address at PC=0x{pc:04x}")
                    break
                
        elif op == 0xc6: # READ_ROM rD, ROM[rA + imm16]
            addr_expr = (regs[rA] + imm16) % len(rom_bytes)
            if z3.is_bv_value(addr_expr):
                addr = addr_expr.as_long()
                regs[rD] = z3.BitVecVal(rom_bytes[addr], 32)
            else:
                try:
                    addr = s.model().eval(addr_expr).as_long() % len(rom_bytes)
                    regs[rD] = z3.BitVecVal(rom_bytes[addr], 32)
                except:
                    print(f"Unresolvable symbolic ROM addr at PC=0x{pc:04x}")
                    break
                
        elif op == 0xe0: # IN_BYTE rD
            if in_idx < len(input_syms):
                regs[rD] = z3.ZeroExt(24, input_syms[in_idx])
                in_idx += 1
            else:
                regs[rD] = z3.BitVecVal(0, 32)
                
        elif op == 0xe1: # OUT_BYTE rA
            pass
            
        pc += 4

    print(f"Finished VM loop after {step_count} steps. Solving Z3 constraints...")
    if s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(input_syms[i]).as_long() for i in range(32)]).decode('ascii')
        print(f"\n==========================================")
        print(f"SUCCESS! FLAG FOUND: {flag_str}")
        print(f"==========================================")
        with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/flag.txt', 'w') as f:
            f.write(flag_str)
    else:
        print("Z3 solver unsat!")

if __name__ == "__main__":
    main()
