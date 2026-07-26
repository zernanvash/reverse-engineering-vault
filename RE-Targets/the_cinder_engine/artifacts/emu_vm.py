#!/usr/bin/env python3
"""Python VM Emulator and Flag Recovery for the_cinder_engine."""

import sys
import z3
from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    print(f"Loaded ROM bytecode: {len(rom_bytes)} bytes")
    
    # Analyze VM logic step-by-step
    # We can trace VM execution with a concrete Python interpreter!
    
    class VM:
        def __init__(self, rom, input_bytes):
            self.rom = rom
            self.input = list(input_bytes)
            self.in_ptr = 0
            self.regs = [0] * 16
            self.mem = [0] * 65536
            self.pc = 0
            self.flag = False
            self.output = []
            
        def step(self):
            if self.pc >= len(self.rom):
                return False
                
            b0 = self.rom[self.pc]
            b1 = self.rom[self.pc + 1]
            b2 = self.rom[self.pc + 2]
            op = self.rom[self.pc + 3]
            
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
                return False
            elif op == 0x11: # MOV
                self.regs[rD] = self.regs[rA]
            elif op == 0x3a: # MOVI
                self.regs[rD] = imm16
            elif op == 0x7c: # ADD
                self.regs[rD] = (self.regs[rA] + self.regs[rB]) & 0xffffffff
            elif op == 0x7d: # SUB
                self.regs[rD] = (self.regs[rA] - self.regs[rB]) & 0xffffffff
            elif op == 0x80: # ADDI
                self.regs[rD] = (self.regs[rA] + imm16) & 0xffffffff
            elif op == 0x2b: # SHL
                self.regs[rD] = (self.regs[rA] << (b2 & 0x1f)) & 0xffffffff
            elif op == 0x2c: # SHR
                self.regs[rD] = (self.regs[rA] >> (b2 & 0x1f)) & 0xffffffff
            elif op == 0x29: # RORI
                rot = (~raw_val + 1) & 0x1f
                v = self.regs[rA]
                self.regs[rD] = (((v >> rot) | (v << (32 - rot)))) & 0xffffffff if rot != 0 else v
            elif op == 0x2a: # ROR
                rot = self.regs[rB] & 0x1f
                v = self.regs[rA]
                self.regs[rD] = (((v >> rot) | (v << (32 - rot)))) & 0xffffffff if rot != 0 else v
            elif op == 0x52: # XOR
                self.regs[rD] = (self.regs[rA] ^ self.regs[rB]) & 0xffffffff
            elif op == 0x53: # AND
                self.regs[rD] = (self.regs[rA] & self.regs[rB]) & 0xffffffff
            elif op == 0x54: # OR
                self.regs[rD] = (self.regs[rA] | self.regs[rB]) & 0xffffffff
            elif op == 0x6b: # MUL
                self.regs[rD] = (self.regs[rA] * self.regs[rB]) & 0xffffffff
            elif op == 0x90: # CMP_EQ
                self.flag = (self.regs[rA] == self.regs[rB])
            elif op == 0xa0: # JMP
                self.pc = self.pc + 4 + simm16
                return True
            elif op == 0xa1: # JNZ
                if self.flag:
                    self.pc = self.pc + 4 + simm16
                    return True
            elif op == 0xa2: # JZ
                if not self.flag:
                    self.pc = self.pc + 4 + simm16
                    return True
            elif op == 0xc4: # LOADB
                addr = (self.regs[rA] + imm16) & 0xffff
                self.regs[rD] = self.mem[addr]
            elif op == 0xc5: # STOREB
                addr = (self.regs[rA] + imm16) & 0xffff
                self.mem[addr] = self.regs[rD] & 0xff
            elif op == 0xc6: # READ_ROM
                addr = (self.regs[rA] + imm16) % len(self.rom)
                self.regs[rD] = self.rom[addr]
            elif op == 0xe0: # IN_BYTE
                if self.in_ptr < len(self.input):
                    self.regs[rD] = self.input[self.in_ptr]
                    self.in_ptr += 1
                else:
                    self.regs[rD] = 0
            elif op == 0xe1: # OUT_BYTE
                self.output.append(self.regs[rA] & 0xff)
            else:
                print(f"Unknown op 0x{op:02x} at PC=0x{self.pc:04x}")
                return False
                
            self.pc += 4
            return True

        def run(self, max_steps=1000000):
            steps = 0
            while steps < max_steps:
                steps += 1
                if not self.step():
                    break
            return bytes(self.output)

    # Test with dummy input of length 32
    test_in = b"HTB{0123456789abcdef0123456789a}"
    vm = VM(rom_bytes, test_in)
    out = vm.run()
    print(f"Test run output ({len(out)} bytes):", out)

if __name__ == "__main__":
    main()
