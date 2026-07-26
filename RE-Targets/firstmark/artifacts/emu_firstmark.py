#!/usr/bin/env python3
"""Minimal RV32I emulator for first-mark.elf with custom instruction hooks."""
import struct

# ===== ELF loading =====
def load_elf(path):
    """Load minimal ELF info needed."""
    with open(path, 'rb') as f:
        data = f.read()
    
    # Parse ELF header
    ei_mag = data[:4]
    assert ei_mag == b'\x7fELF', "Not an ELF"
    ei_class = data[4]  # 1=32-bit, 2=64-bit
    ei_data = data[5]   # 1=LE, 2=BE
    assert ei_class == 1, "Not 32-bit"
    assert ei_data == 1, "Not LE"
    
    e_entry = struct.unpack_from('<I', data, 24)[0]
    e_phoff = struct.unpack_from('<I', data, 28)[0]
    e_phnum = struct.unpack_from('<H', data, 44)[0]
    
    segments = []
    for i in range(e_phnum):
        off = e_phoff + i * 32
        p_type = struct.unpack_from('<I', data, off)[0]
        p_offset = struct.unpack_from('<I', data, off + 4)[0]
        p_vaddr = struct.unpack_from('<I', data, off + 8)[0]
        p_paddr = struct.unpack_from('<I', data, off + 12)[0]
        p_filesz = struct.unpack_from('<I', data, off + 16)[0]
        p_memsz = struct.unpack_from('<I', data, off + 20)[0]
        p_flags = struct.unpack_from('<I', data, off + 24)[0]
        segments.append({
            'type': p_type, 'offset': p_offset, 'vaddr': p_vaddr,
            'filesz': p_filesz, 'memsz': p_memsz, 'flags': p_flags
        })
    
    return e_entry, segments, data


# ===== RV32I Emulator =====
REGS_ZERO = 0
REGS_RA = 1
REGS_SP = 2
REGS_GP = 3
REGS_TP = 4
REGS_T0 = 5
REGS_T1 = 6
REGS_T2 = 7
REGS_S0 = 8
REGS_S1 = 9
REGS_A0 = 10
REGS_A1 = 11
REGS_A2 = 12
REGS_A3 = 13
REGS_A4 = 14
REGS_A5 = 15
REGS_A6 = 16
REGS_A7 = 17
REGS_S2 = 18
REGS_S3 = 19
REGS_S4 = 20
REGS_S5 = 21
REGS_S6 = 22
REGS_S7 = 23
REGS_S8 = 24
REGS_S9 = 25
REGS_S10 = 26
REGS_S11 = 27
REGS_T3 = 28
REGS_T4 = 29
REGS_T5 = 30
REGS_T6 = 31

REG_NAMES = {
    0: 'zero', 1: 'ra', 2: 'sp', 3: 'gp', 4: 'tp',
    5: 't0', 6: 't1', 7: 't2', 8: 's0', 9: 's1',
    10: 'a0', 11: 'a1', 12: 'a2', 13: 'a3', 14: 'a4', 15: 'a5',
    16: 'a6', 17: 'a7', 18: 's2', 19: 's3', 20: 's4',
    21: 's5', 22: 's6', 23: 's7', 24: 's8', 25: 's9',
    26: 's10', 27: 's11', 28: 't3', 29: 't4', 30: 't5', 31: 't6'
}


class RV32Emu:
    def __init__(self, segments, elf_data, entry_point):
        self.regs = [0] * 32
        self.regs[REGS_SP] = 0x80100000  # stack
        self.regs[REGS_RA] = 0  # return = halt
        self.pc = entry_point
        self.memory = bytearray()
        self.mem_regions = []  # (start, data)
        
        # Load ELF segments into memory
        for seg in segments:
            if seg['type'] == 1:  # PT_LOAD
                start = seg['vaddr']
                data = bytearray(seg['memsz'])
                if seg['filesz'] > 0:
                    data[:seg['filesz']] = elf_data[seg['offset']:seg['offset']+seg['filesz']]
                # Extend small BSS to cover stack
                if seg['vaddr'] == 0x80000000:
                    data = bytearray(0x100000)  # 1MB for BSS + stack
                self.mem_regions.append((start, data))
        
        # Map UART at 0x10000000 (dummy memory, writes go nowhere useful)
        uart_mem = bytearray(0x1000)
        self.mem_regions.append((0x10000000, uart_mem))
        
        # Sort by address
        self.mem_regions.sort(key=lambda x: x[0])
        
        # Track memory map
        self._mem_map = {}
        for start, data in self.mem_regions:
            for i in range(len(data)):
                self._mem_map[start + i] = data[i]
        
        # Custom operation hooks
        self.custom_op_a = None  # OP_A: (rs1, rs2) -> rd
        self.custom_op_b = None
        self.custom_op_c = None
        self.custom_op_d = None
        
        # Callbacks
        self.on_uart = None  # called with string
        
        # Instruction count
        self.inst_count = 0
        self.max_inst = 100000
    
    def read_byte(self, addr):
        for start, data in self.mem_regions:
            if start <= addr < start + len(data):
                return data[addr - start]
        return 0
    
    def read_word(self, addr):
        return (self.read_byte(addr) | 
                (self.read_byte(addr+1) << 8) |
                (self.read_byte(addr+2) << 16) |
                (self.read_byte(addr+3) << 24))
    
    def write_byte(self, addr, val):
        for i, (start, data) in enumerate(self.mem_regions):
            if start <= addr < start + len(data):
                data[addr - start] = val & 0xff
                self._mem_map[addr] = val & 0xff
                return
        raise Exception(f"Write to unmapped 0x{addr:08x}")
    
    def write_word(self, addr, val):
        self.write_byte(addr, val & 0xff)
        self.write_byte(addr+1, (val >> 8) & 0xff)
        self.write_byte(addr+2, (val >> 16) & 0xff)
        self.write_byte(addr+3, (val >> 24) & 0xff)
    
    def get_reg(self, r):
        return self.regs[r]
    
    def set_reg(self, r, val):
        if r != 0:  # x0 is read-only
            self.regs[r] = val & 0xffffffff
    
    def step(self):
        if self.pc is None or self.pc == 0:
            return False
        
        instr = self.read_word(self.pc)
        opcode = instr & 0x7f
        
        self.inst_count += 1
        if self.inst_count > self.max_inst:
            raise Exception("Max instructions exceeded")
        
        next_pc = self.pc + 4
        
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
                
            elif opcode in (0x63,):  # BRANCH
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                rs2 = (instr >> 20) & 0x1f
                imm12 = (instr >> 31) & 1
                imm10_5 = (instr >> 25) & 0x3f
                imm4_1 = (instr >> 8) & 0x0f
                imm11 = (instr >> 7) & 1
                imm = (imm12 << 12) | (imm11 << 11) | (imm10_5 << 5) | (imm4_1 << 1)
                if imm & 0x1000:
                    imm = imm - 0x2000
                
                rs1v = self.get_reg(rs1)
                rs2v = self.get_reg(rs2)
                taken = False
                
                if funct3 == 0:  # BEQ
                    taken = rs1v == rs2v
                elif funct3 == 1:  # BNE
                    taken = rs1v != rs2v
                elif funct3 == 4:  # BLT
                    # signed
                    s1 = rs1v if rs1v < 0x80000000 else rs1v - 0x100000000
                    s2 = rs2v if rs2v < 0x80000000 else rs2v - 0x100000000
                    taken = s1 < s2
                elif funct3 == 5:  # BGE
                    s1 = rs1v if rs1v < 0x80000000 else rs1v - 0x100000000
                    s2 = rs2v if rs2v < 0x80000000 else rs2v - 0x100000000
                    taken = s1 >= s2
                elif funct3 == 6:  # BLTU
                    taken = rs1v < rs2v
                elif funct3 == 7:  # BGEU
                    taken = rs1v >= rs2v
                else:
                    raise Exception(f"Unknown branch funct3={funct3}")
                
                if taken:
                    next_pc = self.pc + imm
                    
            elif opcode == 0x03:  # LOAD
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                imm = (instr >> 20) & 0xfff
                if imm & 0x800:
                    imm = imm - 0x1000
                
                addr = self.get_reg(rs1) + imm
                val = self.read_byte(addr)
                
                if funct3 == 0:  # LB (signed byte)
                    if val & 0x80:
                        val = val - 0x100
                elif funct3 == 1:  # LH (signed half)
                    val = val | (self.read_byte(addr+1) << 8)
                    if val & 0x8000:
                        val = val - 0x10000
                elif funct3 == 2:  # LW (word)
                    val = val | (self.read_byte(addr+1) << 8) | (self.read_byte(addr+2) << 16) | (self.read_byte(addr+3) << 24)
                elif funct3 == 4:  # LBU (unsigned byte)
                    pass
                elif funct3 == 5:  # LHU (unsigned half)
                    val = val | (self.read_byte(addr+1) << 8)
                else:
                    raise Exception(f"Unknown load funct3={funct3}")
                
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
                elif funct3 == 1:  # SH
                    self.write_byte(addr, val & 0xff)
                    self.write_byte(addr+1, (val >> 8) & 0xff)
                elif funct3 == 2:  # SW
                    self.write_word(addr, val)
                else:
                    raise Exception(f"Unknown store funct3={funct3}")
                    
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
                    shamt = imm & 0x1f
                    result = rs1v << shamt
                elif funct3 == 2:  # SLTI
                    s = rs1v if rs1v < 0x80000000 else rs1v - 0x100000000
                    result = 1 if s < imm else 0
                elif funct3 == 3:  # SLTIU
                    result = 1 if rs1v < (imm & 0xffffffff) else 0
                elif funct3 == 4:  # XORI
                    result = rs1v ^ imm
                elif funct3 == 5:  # SRLI / SRAI
                    shamt = imm & 0x1f
                    if (instr >> 30) & 1:  # SRAI
                        signed = rs1v if rs1v < 0x80000000 else rs1v - 0x100000000
                        result = (signed >> shamt) & 0xffffffff
                    else:  # SRLI
                        result = rs1v >> shamt
                elif funct3 == 6:  # ORI
                    result = rs1v | imm
                elif funct3 == 7:  # ANDI
                    result = rs1v & imm
                else:
                    raise Exception(f"Unknown op-imm funct3={funct3}")
                
                self.set_reg(rd, result & 0xffffffff)
                
            elif opcode == 0x33:  # OP (R-type)
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                rs2 = (instr >> 20) & 0x1f
                funct7 = (instr >> 25) & 0x7f
                
                rs1v = self.get_reg(rs1)
                rs2v = self.get_reg(rs2)
                
                if funct3 == 0:
                    if funct7 == 0:  # ADD
                        result = rs1v + rs2v
                    elif funct7 == 0x20:  # SUB
                        result = rs1v - rs2v
                    elif funct7 == 1:  # MUL
                        result = rs1v * rs2v
                    else:
                        raise Exception(f"Unknown R-type f3=0 f7=0x{funct7:02x}")
                elif funct3 == 1:
                    if funct7 == 0:  # SLL
                        result = rs1v << (rs2v & 0x1f)
                    elif funct7 == 1:  # MULH
                        result = ((rs1v if rs1v < 0x80000000 else rs1v - 0x100000000) * 
                                  (rs2v if rs2v < 0x80000000 else rs2v - 0x100000000)) >> 32
                    else:
                        raise Exception(f"Unknown R-type f3=1 f7=0x{funct7:02x}")
                elif funct3 == 2:
                    if funct7 == 0:  # SLT
                        s1 = rs1v if rs1v < 0x80000000 else rs1v - 0x100000000
                        s2 = rs2v if rs2v < 0x80000000 else rs2v - 0x100000000
                        result = 1 if s1 < s2 else 0
                    elif funct7 == 1:  # MULHSU
                        result = ((rs1v if rs1v < 0x80000000 else rs1v - 0x100000000) * rs2v) >> 32
                    else:
                        raise Exception(f"Unknown R-type f3=2 f7=0x{funct7:02x}")
                elif funct3 == 3:
                    if funct7 == 0:  # SLTU
                        result = 1 if rs1v < rs2v else 0
                    elif funct7 == 1:  # MULHU
                        result = (rs1v * rs2v) >> 32
                    else:
                        raise Exception(f"Unknown R-type f3=3 f7=0x{funct7:02x}")
                elif funct3 == 4:  # XOR
                    result = rs1v ^ rs2v
                elif funct3 == 5:
                    if funct7 == 0:  # SRL
                        result = rs1v >> (rs2v & 0x1f)
                    elif funct7 == 0x20:  # SRA
                        signed = rs1v if rs1v < 0x80000000 else rs1v - 0x100000000
                        result = (signed >> (rs2v & 0x1f)) & 0xffffffff
                    else:
                        raise Exception(f"Unknown R-type f3=5 f7=0x{funct7:02x}")
                elif funct3 == 6:  # OR
                    result = rs1v | rs2v
                elif funct3 == 7:  # AND
                    result = rs1v & rs2v
                else:
                    raise Exception(f"Unknown R-type funct3={funct3}")
                
                self.set_reg(rd, result & 0xffffffff)
                
            elif opcode == 0x0b:  # CUSTOM-0
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                rs2 = (instr >> 20) & 0x1f
                funct7 = (instr >> 25) & 0x7f
                
                rs1v = self.get_reg(rs1)
                rs2v = self.get_reg(rs2)
                
                if funct3 == 0 and funct7 == 0:  # OP_A
                    result = self.custom_op_a(rs1v, rs2v) if self.custom_op_a else rs1v
                    self.set_reg(rd, result & 0xffffffff)
                elif funct3 == 1 and funct7 == 0:  # OP_B
                    result = self.custom_op_b(rs1v, rs2v) if self.custom_op_b else rs1v
                    self.set_reg(rd, result & 0xffffffff)
                else:
                    raise Exception(f"Unknown CUSTOM-0 f3={funct3} f7={funct7}")
                    
            elif opcode == 0x2b:  # CUSTOM-1
                rd = (instr >> 7) & 0x1f
                funct3 = (instr >> 12) & 7
                rs1 = (instr >> 15) & 0x1f
                rs2 = (instr >> 20) & 0x1f
                funct7 = (instr >> 25) & 0x7f
                
                rs1v = self.get_reg(rs1)
                rs2v = self.get_reg(rs2)
                
                if funct3 == 0 and funct7 == 0:  # OP_C
                    result = self.custom_op_c(rs1v, rs2v) if self.custom_op_c else rs1v
                    self.set_reg(rd, result & 0xffffffff)
                elif funct3 == 0 and funct7 == 1:  # OP_D
                    if self.custom_op_d:
                        self.custom_op_d(rs1v, rs2v)
                    # rd=x0, result discarded
                else:
                    raise Exception(f"Unknown CUSTOM-1 f3={funct3} f7={funct7}")
                    
            elif opcode == 0x73:  # SYSTEM (ECALL, EBREAK, CSR)
                funct3 = (instr >> 12) & 7
                if funct3 == 0:
                    # ECALL or EBREAK
                    raise Exception(f"ECALL/EBREAK at 0x{self.pc:08x}")
                else:
                    # CSR access - skip for now
                    pass
                    
            else:
                raise Exception(f"Unknown opcode 0x{opcode:02x} at 0x{self.pc:08x}")
        
        except Exception as e:
            print(f"  EXCEPTION at 0x{self.pc:08x}: {e}")
            raise
        
        self.pc = next_pc
        return True
    
    def run(self, start_pc=None, end_pc=None):
        if start_pc is not None:
            self.pc = start_pc
        while self.pc is not None:
            if end_pc is not None and self.pc >= end_pc:
                break
            if not self.step():
                break
        return self.pc
    
    def dump_state(self):
        print(f"PC = 0x{self.pc:08x}")
        for r in [2, 1, 10, 11, 12, 13, 5, 6, 7, 8, 9, 18, 19, 20, 28, 29, 30, 31]:
            print(f"  {REG_NAMES[r]} = 0x{self.regs[r]:08x} ({self.regs[r]})")
    
    def dump_regs(self, reglist):
        for r in reglist:
            val = self.regs[r]
            print(f"  {REG_NAMES[r]} = 0x{val:08x}")


# ===== Main =====
if __name__ == '__main__':
    import sys
    path = '/home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf'
    entry, segments, elf_data = load_elf(path)
    
    emu = RV32Emu(segments, elf_data, entry)
    
    # Print segments
    print("Segments:")
    for seg in segments:
        print(f"  type={seg['type']} vaddr=0x{seg['vaddr']:08x} memsz=0x{seg['memsz']:x} filesz=0x{seg['filesz']:x}")
    
    # Verify data access
    key1 = [emu.read_byte(0x200001f4 + i) for i in range(16)]
    key2 = [emu.read_byte(0x20000204 + i) for i in range(16)]
    key3 = [emu.read_byte(0x20000214 + i) for i in range(16)]
    text = [emu.read_byte(0x20000224 + i) for i in range(16)]
    
    print("\nVerified key data:")
    print(f"  key1: {[hex(b) for b in key1]}")
    print(f"  key2: {[hex(b) for b in key2]}")
    print(f"  key3: {[hex(b) for b in key3]}")
    print(f"  text: {repr(bytes(text))}")
    
    # Dump instructions in validate function
    print("\n=== Validate function disassembly ===")
    for addr in range(0x200000d0, 0x20000178, 4):
        instr = emu.read_word(addr)
        opcode = instr & 0x7f
        if opcode == 0x33:  # R-type
            rd = (instr >> 7) & 0x1f
            f3 = (instr >> 12) & 7
            rs1 = (instr >> 15) & 0x1f
            rs2 = (instr >> 20) & 0x1f
            f7 = (instr >> 25) & 0x7f
            name = f"R: f3={f3} f7=0x{f7:02x} rd={REG_NAMES[rd]} rs1={REG_NAMES[rs1]} rs2={REG_NAMES[rs2]}"
            print(f"  0x{addr:08x}: {name}")
        elif opcode == 0x13:  # I-type
            rd = (instr >> 7) & 0x1f
            f3 = (instr >> 12) & 7
            rs1 = (instr >> 15) & 0x1f
            imm = (instr >> 20) & 0xfff
            if imm & 0x800:
                imm = imm - 0x1000
            name = f"I: f3={f3} rd={REG_NAMES[rd]} rs1={REG_NAMES[rs1]} imm={imm}"
            print(f"  0x{addr:08x}: {name}")
        elif opcode == 3:  # LOAD
            rd = (instr >> 7) & 0x1f
            f3 = (instr >> 12) & 7
            rs1 = (instr >> 15) & 0x1f
            imm = (instr >> 20) & 0xfff
            if imm & 0x800:
                imm = imm - 0x1000
            load_n = {0:'LB',1:'LH',2:'LW',4:'LBU',5:'LHU'}
            name = f"{load_n.get(f3,f'L-f3={f3}')} {REG_NAMES[rd]}, {imm}({REG_NAMES[rs1]})"
            print(f"  0x{addr:08x}: {name}")
        elif opcode == 0x23:  # STORE
            f3 = (instr >> 12) & 7
            rs1 = (instr >> 15) & 0x1f
            rs2 = (instr >> 20) & 0x1f
            imm11_5 = (instr >> 25) & 0x7f
            imm4_0 = (instr >> 7) & 0x1f
            imm = (imm11_5 << 5) | imm4_0
            if imm & 0x800:
                imm = imm - 0x1000
            store_n = {0:'SB',1:'SH',2:'SW'}
            name = f"{store_n.get(f3,f'S-f3={f3}')} {REG_NAMES[rs2]}, {imm}({REG_NAMES[rs1]})"
            print(f"  0x{addr:08x}: {name}")
        elif opcode == 0x0b:  # CUSTOM-0
            rd = (instr >> 7) & 0x1f
            f3 = (instr >> 12) & 7
            rs1 = (instr >> 15) & 0x1f
            rs2 = (instr >> 20) & 0x1f
            f7 = (instr >> 25) & 0x7f
            print(f"  0x{addr:08x}: CUSTOM-0 rd={REG_NAMES[rd]} f3={f3} rs1={REG_NAMES[rs1]} rs2={REG_NAMES[rs2]} f7={f7}")
        elif opcode == 0x2b:  # CUSTOM-1
            rd = (instr >> 7) & 0x1f
            f3 = (instr >> 12) & 7
            rs1 = (instr >> 15) & 0x1f
            rs2 = (instr >> 20) & 0x1f
            f7 = (instr >> 25) & 0x7f
            print(f"  0x{addr:08x}: CUSTOM-1 rd={REG_NAMES[rd]} f3={f3} rs1={REG_NAMES[rs1]} rs2={REG_NAMES[rs2]} f7={f7}")
        elif opcode == 0x37:
            rd = (instr >> 7) & 0x1f
            imm = instr & 0xfffff000
            print(f"  0x{addr:08x}: LUI {REG_NAMES[rd]}, 0x{imm>>12:x}")
        elif opcode == 0x17:
            rd = (instr >> 7) & 0x1f
            imm = instr & 0xfffff000
            print(f"  0x{addr:08x}: AUIPC {REG_NAMES[rd]}, 0x{imm>>12:x}")
        elif opcode == 0x6f:  # JAL
            rd = (instr >> 7) & 0x1f
            imm20 = (instr >> 31) & 1
            imm10_1 = (instr >> 21) & 0x3ff
            imm11 = (instr >> 20) & 1
            imm19_12 = (instr >> 12) & 0xff
            imm = (imm20 << 20) | (imm19_12 << 12) | (imm11 << 11) | (imm10_1 << 1)
            if imm & 0x100000:
                imm = imm - 0x200000
            print(f"  0x{addr:08x}: JAL {REG_NAMES[rd]}, {imm} (->0x{addr+imm:08x})")
        elif opcode == 0x67:  # JALR
            rd = (instr >> 7) & 0x1f
            f3 = (instr >> 12) & 7
            rs1 = (instr >> 15) & 0x1f
            imm = (instr >> 20) & 0xfff
            if imm & 0x800:
                imm = imm - 0x1000
            print(f"  0x{addr:08x}: JALR {REG_NAMES[rd]}, {imm}({REG_NAMES[rs1]})")
        elif opcode == 0x73:  # SYSTEM
            f3 = (instr >> 12) & 7
            if f3 == 0:
                print(f"  0x{addr:08x}: ECALL/EBREAK")
            else:
                rd = (instr >> 7) & 0x1f
                rs1 = (instr >> 15) & 0x1f
                csr = (instr >> 20) & 0xfff
                print(f"  0x{addr:08x}: CSR f3={f3} rd={REG_NAMES[rd]} rs1={REG_NAMES[rs1]} csr=0x{csr:03x}")
        else:
            print(f"  0x{addr:08x}: opcode=0x{opcode:02x} value=0x{instr:08x}")
