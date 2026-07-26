#!/usr/bin/env python3
"""Direct Python constraint extraction and Z3 solver for the_cinder_engine."""

import z3
from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    print(f"Loaded ROM bytecode: {len(rom_bytes)} bytes")
    
    # Trace execution with Python lists/dict to build clean Z3 equations
    # input[0..31] are symbolic Z3 BitVecs
    inputs = [z3.BitVec(f"flag_{i}", 8) for i in range(32)]
    
    s = z3.Solver()
    
    # Printable ASCII constraints
    s.add(inputs[0] == ord('H'))
    s.add(inputs[1] == ord('T'))
    s.add(inputs[2] == ord('B'))
    s.add(inputs[3] == ord('{'))
    s.add(inputs[31] == ord('}'))
    
    for i in range(4, 31):
        ch = inputs[i]
        s.add(ch >= 32, ch <= 126)
        
    regs = [z3.BitVecVal(0, 32) for _ in range(16)]
    mem = [z3.BitVecVal(0, 8) for _ in range(512)]
    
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
            
        rD = (b0 >> 4) & 0xf
        rA = b0 & 0xf
        rB = (b2 >> 4) & 0xf if (op in [0x7c, 0x7d, 0x52, 0x53, 0x54, 0x6b, 0x90]) else (b2 & 0xf)
        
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
            regs[rD] = regs[rA] << (b2 & 0x1f)
        elif op == 0x2c:
            regs[rD] = z3.LShR(regs[rA], b2 & 0x1f)
        elif op == 0x29:
            rot = (~raw_val + 1) & 0x1f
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
            pass # CMP_EQ
        elif op == 0xa0: # JMP
            pc = pc + 4 + simm16
            continue
        elif op == 0xa1: # JNZ
            pc = pc + 4 + simm16
            continue
        elif op == 0xa2: # JZ
            pc = pc + 4 + simm16
            continue
        elif op == 0xc4: # LOADB rD, [rA + imm16]
            addr = (regs[rA] + imm16)
            if z3.is_bv_value(addr):
                regs[rD] = z3.ZeroExt(24, mem[addr.as_long() & 0x1ff])
            else:
                print(f"Non-concrete LOADB addr at PC=0x{pc:04x}")
                break
        elif op == 0xc5: # STOREB [rA + imm16], rD
            addr = (regs[rA] + imm16)
            if z3.is_bv_value(addr):
                mem[addr.as_long() & 0x1ff] = z3.Extract(7, 0, regs[rD])
            else:
                print(f"Non-concrete STOREB addr at PC=0x{pc:04x}")
                break
        elif op == 0xc6: # READ_ROM rD, ROM[rA + imm16]
            addr = (regs[rA] + imm16)
            if z3.is_bv_value(addr):
                idx = addr.as_long() % len(rom_bytes)
                regs[rD] = z3.BitVecVal(rom_bytes[idx], 32)
            else:
                print(f"Non-concrete READ_ROM addr at PC=0x{pc:04x}")
                break
        elif op == 0xe0: # IN_BYTE rD
            if in_idx < 32:
                regs[rD] = z3.ZeroExt(24, inputs[in_idx])
                in_idx += 1
            else:
                regs[rD] = z3.BitVecVal(0, 32)
        elif op == 0xe1: # OUT_BYTE
            pass
            
        pc += 4

    print("Solving Z3 system...")
    if s.check() == z3.sat:
        m = s.model()
        flag_str = bytes([m.eval(inputs[i]).as_long() for i in range(32)]).decode('ascii')
        print("\n==========================================")
        print(f"SUCCESS! FLAG FOUND: {flag_str}")
        print("==========================================")
        with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/flag.txt', 'w') as f:
            f.write(flag_str)
    else:
        print("Z3 solver returned UNSAT!")

if __name__ == "__main__":
    main()
