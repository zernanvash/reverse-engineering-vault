#!/usr/bin/env python3
"""
Oracle-based brute-force solver for first-mark.elf.
Uses the patched emulator to test each flag byte position independently.
"""
import struct
import sys
import os

# ===== Data arrays =====
key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
text = list(b' keep your steel')
Y_target = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

# RV32I register constants
REGS_A0 = 10
REGS_A1 = 11
REGS_A2 = 12
REGS_A3 = 13
REGS_S0 = 8
REGS_S1 = 9
REGS_S2 = 18
REGS_S3 = 19
REGS_S4 = 20

# ===== Mini emulator with custom op hooks =====
class RV32Emu:
    def __init__(self, binary_path, op_a_op, op_b_op):
        with open(binary_path, 'rb') as f:
            self.data = bytearray(f.read())
        
        # Parse segments from ELF
        e_phoff = struct.unpack_from('<I', self.data, 28)[0]
        e_phnum = struct.unpack_from('<H', self.data, 44)[0]
        
        self.mem = {}  # addr -> byte
        self.segments = []
        
        for i in range(e_phnum):
            off = e_phoff + i * 32
            p_type = struct.unpack_from('<I', self.data, off)[0]
            p_offset = struct.unpack_from('<I', self.data, off + 4)[0]
            p_vaddr = struct.unpack_from('<I', self.data, off + 8)[0]
            p_filesz = struct.unpack_from('<I', self.data, off + 16)[0]
            p_memsz = struct.unpack_from('<I', self.data, off + 20)[0]
            
            if p_type == 1:  # PT_LOAD
                for j in range(p_memsz):
                    addr = p_vaddr + j
                    if j < p_filesz:
                        self.mem[addr] = self.data[p_offset + j]
                    else:
                        self.mem[addr] = 0
                self.segments.append({
                    'vaddr': p_vaddr, 'memsz': p_memsz, 'filesz': p_filesz,
                    'offset': p_offset, 'type': p_type
                })
        
        # Add stack memory
        for addr in range(0x80000000, 0x80100000):
            self.mem[addr] = 0
        
        # State
        self.regs = [0] * 32
        self.regs[REGS_S0] = 0x80000000  # input buffer
        self.regs[2] = 0x80001000  # SP
        self.pc = 0x20000100  # validate function
        self.inst_count = 0
        self.max_inst = 10000
        
        # Custom op semantic hooks
        self.op_a_sem = op_a_op  # string: 'XOR', 'ADD', 'SUB', 'AND', 'OR', 'PASS'
        self.op_b_sem = op_b_op
        
        # Chain tracking
        self.chain = 0xA5
        self.carry = 0
    
    def read_byte(self, addr):
        return self.mem.get(addr, 0)
    
    def read_word(self, addr):
        return (self.read_byte(addr) | 
                (self.read_byte(addr+1) << 8) |
                (self.read_byte(addr+2) << 16) |
                (self.read_byte(addr+3) << 24))
    
    def write_byte(self, addr, val):
        self.mem[addr] = val & 0xff
    
    def get_reg(self, r):
        return self.regs[r]
    
    def set_reg(self, r, val):
        if r != 0:
            self.regs[r] = val & 0xffffffff
    
    def step(self, record_op_c=False):
        """Single step. Returns (op_c_input, op_c_output, match) or None."""
        if self.pc is None or self.pc >= 0x20000200:
            return None
        
        instr = self.read_word(self.pc)
        opcode = instr & 0x7f
        next_pc = self.pc + 4
        self.inst_count += 1
        
        if self.inst_count > self.max_inst:
            return None
        
        result = None
        
        try:
            if opcode == 0x37:  # LUI
                rd = (instr >> 7) & 0x1f
                imm = instr & 0xfffff000
                self.set_reg(rd, imm)
                
            elif opcode == 0x17:  # AUIPC
                rd = (instr >> 7) & 0x1f
                imm = instr & 0xfffff000
                self.set_reg(rd, self.pc + imm)
                
            elif opcode == 0x6f:  # JAL
                rd = (instr >> 7) & 0x1f
                imm20 = (instr >> 31) & 1
                imm10_1 = (instr >> 21) & 0x3ff
                imm11 = (instr >> 20) & 1
                imm19_12 = (instr >> 12) & 0xff
                imm = (imm20 << 20) | (imm19_12 << 12) | (imm11 << 11) | (imm10_1 << 1)
                if imm & 0x100000:
                    imm = imm - 0x200000
                self.set_reg(rd, self.pc + 4)
                next_pc = self.pc + imm
                
            elif opcode == 0x67:  # JALR
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                imm = (instr >> 20) & 0xfff
                if imm & 0x800:
                    imm = imm - 0x1000
                self.set_reg(rd, self.pc + 4)
                next_pc = (self.get_reg(rs1) + imm) & 0xfffffffe
                
            elif opcode in (0x63,):  # BRANCH - patch the failure branch to NOP
                # Just NOP all branches in validate function
                pass
                    
            elif opcode == 0x03:  # LOAD
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                imm = (instr >> 20) & 0xfff
                if imm & 0x800:
                    imm = imm - 0x1000
                addr = self.get_reg(rs1) + imm
                val = self.read_byte(addr)
                if funct3 == 0:  # LB
                    if val & 0x80:
                        val = val - 0x100
                elif funct3 == 2:  # LW
                    val = val | (self.read_byte(addr+1) << 8) | (self.read_byte(addr+2) << 16) | (self.read_byte(addr+3) << 24)
                elif funct3 == 4:  # LBU
                    pass
                self.set_reg(rd, val)
                
            elif opcode == 0x23:  # STORE
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                rs2 = (instr >> 20) & 0x1f
                imm11_5 = (instr >> 25) & 0x7f
                imm4_0 = (instr >> 7) & 0x1f
                imm = (imm11_5 << 5) | imm4_0
                if imm & 0x800:
                    imm = imm - 0x1000
                addr = self.get_reg(rs1) + imm
                val = self.get_reg(rs2)
                if funct3 == 0:  # SB
                    self.write_byte(addr, val & 0xff)
                elif funct3 == 2:  # SW
                    self.write_word(addr, val)
                    
            elif opcode == 0x13:  # OP-IMM
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                imm = (instr >> 20) & 0xfff
                if imm & 0x800:
                    imm = imm - 0x1000
                rs1v = self.get_reg(rs1)
                if funct3 == 0:  # ADDI
                    result = rs1v + imm
                elif funct3 == 1:  # SLLI
                    result = rs1v << (imm & 0x1f)
                elif funct3 == 4:  # XORI
                    result = rs1v ^ imm
                elif funct3 == 6:  # ORI
                    result = rs1v | imm
                elif funct3 == 7:  # ANDI
                    result = rs1v & imm
                elif funct3 == 5:  # SRLI/SRAI
                    if (instr >> 30) & 1:  # SRAI
                        signed = rs1v if rs1v < 0x80000000 else rs1v - 0x100000000
                        result = (signed >> (imm & 0x1f)) & 0xffffffff
                    else:
                        result = rs1v >> (imm & 0x1f)
                else:
                    result = 0
                self.set_reg(rd, result & 0xffffffff)
                
            elif opcode == 0x33:  # R-type
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                rs2 = (instr >> 20) & 0x1f
                funct7 = (instr >> 25) & 0x7f
                rs1v = self.get_reg(rs1)
                rs2v = self.get_reg(rs2)
                
                if funct3 == 0 and funct7 == 0:  # ADD
                    result = rs1v + rs2v
                elif funct3 == 0 and funct7 == 0x20:  # SUB
                    result = rs1v - rs2v
                elif funct3 == 4:  # XOR
                    result = rs1v ^ rs2v
                elif funct3 == 6:  # OR
                    result = rs1v | rs2v
                elif funct3 == 7:  # AND
                    result = rs1v & rs2v
                else:
                    result = 0
                self.set_reg(rd, result & 0xffffffff)
                
            elif opcode == 0x0b:  # CUSTOM-0 — emulate OP_A or OP_B
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                rs2 = (instr >> 20) & 0x1f
                
                rs1v = self.get_reg(rs1) & 0xFF
                rs2v = self.get_reg(rs2) & 0xFF
                
                if funct3 == 0:  # OP_A
                    op_name = self.op_a_sem
                else:  # funct3 == 1 — OP_B
                    op_name = self.op_b_sem
                
                if op_name == 'PASS':
                    result = rs1v
                elif op_name == 'XOR':
                    result = rs1v ^ rs2v
                elif op_name == 'ADD':
                    result = (rs1v + rs2v) & 0xFF
                elif op_name == 'SUB':
                    result = (rs1v - rs2v) & 0xFF
                elif op_name == 'AND':
                    result = rs1v & rs2v
                elif op_name == 'OR':
                    result = rs1v | rs2v
                elif op_name == 'MUL':
                    result = (rs1v * rs2v) & 0xFF
                else:
                    result = rs1v
                
                self.set_reg(rd, result & 0xff)
                
            elif opcode == 0x2b:  # CUSTOM-1 — emulate OP_C or OP_D
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                rs2 = (instr >> 20) & 0x1f
                funct7 = (instr >> 25) & 0x7f
                
                rs1v = self.get_reg(rs1) & 0xFF  # a0 = OP_B result
                rs2v = self.get_reg(rs2) & 0xFF  # a2 = chain
                
                if funct3 == 0 and funct7 == 0:  # OP_C
                    # Known formula: out = a0 ^ chain ^ carry
                    # carry = old_a0 & chain
                    a0_in = rs1v
                    chain = rs2v
                    
                    carry_old = self.carry
                    out = (a0_in ^ chain ^ carry_old) & 0xFF
                    self.carry_new = (a0_in & chain) & 0xFF
                    
                    result = out
                    self.set_reg(rd, result & 0xff)
                    
                    if record_op_c:
                        result = ('OP_C', a0_in, chain, carry_old, out)
                        self.last_op_c_result = result
                    
                elif funct3 == 0 and funct7 == 1:  # OP_D
                    # Compare a0 (OP_C result) with a3 (key3[i])
                    # Result goes to /dev/null (rd=x0)
                    pass
            
            elif opcode == 0x73:  # SYSTEM
                pass
            
            self.pc = next_pc
            
        except Exception as e:
            return None
        
        return result
    
    def run_until_op_c(self, input_byte, pos):
        """Run the validate function with input_byte at position pos.
        Returns (a0_after_op_c, expected_key3, match) if OP_C is reached, else None."""
        
        # Reset state
        self.regs = [0] * 32
        self.regs[REGS_S0] = 0x80000000
        self.regs[2] = 0x80100000
        self.regs[REGS_S1] = pos  # loop counter index
        self.pc = 0x20000100
        self.inst_count = 0
        self.chain = 0xA5
        self.carry = 0
        self.last_op_c_result = None
        
        # Set up input buffer at s0
        input_addr = self.regs[REGS_S0]
        for i in range(16):
            self.write_byte(input_addr + i, 0)  # zero pad
        self.write_byte(input_addr + pos, input_byte)
        
        # Set up data section addresses
        # s2 = address of key1 array
        self.regs[REGS_S2] = 0x200001f4
        # s3 = address of key2 array
        self.regs[REGS_S3] = 0x20000204
        # s4 = address of key3 array
        self.regs[REGS_S4] = 0x20000214
        
        # Also write key arrays into emulator memory for LOAD instructions
        for i in range(16):
            self.write_byte(0x200001f4 + i, key1[i])
            self.write_byte(0x20000204 + i, key2[i])
            self.write_byte(0x20000214 + i, key3[i])
        
        # Run until we hit PC after OP_C (0x200000e8) or timeout
        for _ in range(500):
            result = self.step(record_op_c=True)
            if self.last_op_c_result is not None:
                # We just executed OP_C
                r = self.last_op_c_result
                expected = key3[pos]
                return {
                    'a0_in': r[1],
                    'chain': r[2],
                    'carry': r[3],
                    'a0_out': r[4],
                    'expected': expected,
                    'match': r[4] == expected
                }
            if self.pc is None or self.pc >= 0x20000200:
                break
        
        return None


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    binary_path = '/home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf'
    
    if not os.path.exists(binary_path):
        print(f"Binary not found at {binary_path}")
        return
    
    op_names = ['PASS', 'XOR', 'ADD', 'SUB', 'AND', 'OR']
    
    print("=" * 70)
    print("FIRST-MARK ORACLE BRUTE-FORCE SOLVER")
    print("=" * 70)
    
    for op_a in op_names:
        for op_b in op_names:
            print(f"\n--- Model: OP_A={op_a}, OP_B={op_b} ---")
            
            # For each position, find candidate bytes
            flag_candidates = []
            all_printable = True
            
            for pos in range(16):
                if pos > 0:
                    # Quick check: run previous position's candidates
                    pass
                
                emu = RV32Emu(binary_path, op_a, op_b)
                found_bytes = []
                
                for test_byte in range(256):
                    result = emu.run_until_op_c(test_byte, pos)
                    if result and result['match']:
                        found_bytes.append(test_byte)
                        if len(found_bytes) > 10:
                            break  # Too many candidates, skip rest
                
                if len(found_bytes) == 0:
                    print(f"  Position {pos}: NO candidates found")
                    all_printable = False
                    break
                elif len(found_bytes) > 3:
                    print(f"  Position {pos}: {len(found_bytes)} candidates (too many)")
                    all_printable = False
                    break
                else:
                    chars = [chr(b) if 32 <= b < 127 else '?' for b in found_bytes]
                    print(f"  Position {pos}: candidates={[hex(b) for b in found_bytes]} chars={chars}")
                    flag_candidates.append(found_bytes)
            
            # If we have candidates for all positions, check if any form a valid flag
            if all_printable and len(flag_candidates) == 16:
                # Check if there's exactly one candidate per position
                if all(len(c) == 1 for c in flag_candidates):
                    flag_bytes = bytes([c[0] for c in flag_candidates])
                    flag_str = flag_bytes.decode('latin-1', errors='replace')
                    is_printable = all(32 <= b < 127 for b in flag_bytes)
                    starts_htb = flag_bytes.startswith(b'HTB{')
                    print(f"  >>> CANDIDATE FLAG: {flag_str}")
                    print(f"  >>> Printable: {is_printable}, Starts HTB: {starts_htb}")
                    
                    if is_printable and starts_htb:
                        print("\n" + "!" * 70)
                        print(f"!!! SOLVED with OP_A={op_a}, OP_B={op_b} !!!")
                        print(f"!!! FLAG: {flag_str} !!!")
                        print("!" * 70)
                        
                        # Save flag
                        flag_path = os.path.join(script_dir, 'flag.txt')
                        with open(flag_path, 'w') as f:
                            f.write(flag_str)
                        print(f"Saved to {flag_path}")
                        return
                else:
                    # Multiple candidates at some positions
                    print(f"  >>> Multiple candidates exist, checking combinations...")
                    # Try to find any combination that's all-printable and starts with HTB{
                    import itertools
                    combo_count = 1
                    for c in flag_candidates:
                        combo_count *= len(c)
                    if combo_count <= 256:
                        for combo in itertools.product(*flag_candidates):
                            fb = bytes(combo)
                            if fb.startswith(b'HTB{') and all(32 <= b < 127 for b in fb):
                                flag_str = fb.decode('ascii', errors='replace')
                                print(f"\n  !!! FOUND: {flag_str} with OP_A={op_a}, OP_B={op_b} !!!")
                                flag_path = os.path.join(script_dir, 'flag.txt')
                                with open(flag_path, 'w') as f:
                                    f.write(flag_str)
                                print(f"  Saved to {flag_path}")
                                return

    print("\n" + "=" * 70)
    print("NO SOLVING MODEL FOUND")
    print("=" * 70)


if __name__ == '__main__':
    main()
