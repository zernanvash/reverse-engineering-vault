#!/usr/bin/env python3
"""Exact Z3 Solver for the_cinder_engine VM."""

import z3
from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    print(f"Loaded ROM bytecode: {len(rom_bytes)} bytes")
    
    s = z3.Solver()
    
    # 32 input bytes for flag
    input_syms = [z3.BitVec(f"flag_{i}", 8) for i in range(32)]
    
    # HTB{...} format constraints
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
    
    flag_cond = True
    in_idx = 0
    pc = 0
    step_count = 0
    
    print("Tracing bytecode execution...")
    
    while pc < len(rom_bytes):
        step_count += 1
        
        if pc == 0x1094:
            print(f"Reached final validation check at PC=0x1094 after {step_count} steps!")
            s.add(regs[12] == regs[11])
            break
            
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
            
        rD = (b2 >> 4) & 0xf
        rA = b2 & 0xf
        rB = b0 & 0xf
        
        if op == 0x00:
            break
        elif op == 0x11:
            regs[rD] = regs[rA]
        elif op == 0x3a:
            regs[rD] = z3.BitVecVal(imm16, 32)
        elif op == 0x7c:
            regs[rD] = regs[rA] + regs[rB]
        elif op == 0x7d:
            regs[rD] = regs[rA] - regs[rB]
        elif op == 0x80:
            regs[rD] = regs[rA] + z3.BitVecVal(imm16, 32)
        elif op == 0x2b:
            regs[rD] = regs[rA] << (b0 & 0x1f)
        elif op == 0x2c:
            regs[rD] = z3.LShR(regs[rA], b0 & 0x1f)
        elif op == 0x29:
            rot = (-imm16) & 0x1f
            regs[rD] = z3.RotateRight(regs[rA], rot)
        elif op == 0x2a:
            if z3.is_bv_value(regs[rB]):
                rot = regs[rB].as_long() & 0x1f
                regs[rD] = z3.RotateRight(regs[rA], rot)
            else:
                regs[rD] = z3.RotateRight(regs[rA], regs[rB] & 0x1f)
        elif op == 0x52:
            regs[rD] = regs[rA] ^ regs[rB]
        elif op == 0x53:
            regs[rD] = regs[rA] & regs[rB]
        elif op == 0x54:
            regs[rD] = regs[rA] | regs[rB]
        elif op == 0x6b:
            regs[rD] = regs[rA] * regs[rB]
        elif op == 0x90:
            pass
        elif op == 0xa0:
            pc = pc + 4 + simm16
            continue
        elif op == 0xa1:
            pc = pc + 4 + simm16
            continue
        elif op == 0xa2:
            pc = pc + 4 + simm16
            continue
        elif op == 0xc4:
            addr = (regs[rA] + imm16)
            if z3.is_bv_value(addr):
                regs[rD] = z3.ZeroExt(24, mem[addr.as_long() & 0xff])
            else:
                print(f"Non-concrete LOADB addr at PC=0x{pc:04x}")
                break
        elif op == 0xc5:
            addr = (regs[rA] + imm16)
            if z3.is_bv_value(addr):
                mem[addr.as_long() & 0xff] = z3.Extract(7, 0, regs[rD])
            else:
                print(f"Non-concrete STOREB addr at PC=0x{pc:04x}")
                break
        elif op == 0xc6:
            addr = (regs[rA] + imm16)
            if z3.is_bv_value(addr):
                idx = addr.as_long() % len(rom_bytes)
                regs[rD] = z3.BitVecVal(rom_bytes[idx], 32)
            else:
                print(f"Non-concrete READ_ROM addr at PC=0x{pc:04x}")
                break
        elif op == 0xe0:
            if in_idx < 32:
                regs[rD] = z3.ZeroExt(24, input_syms[in_idx])
                in_idx += 1
            else:
                regs[rD] = z3.BitVecVal(0, 32)
        elif op == 0xe1:
            pass
            
        pc += 4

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
