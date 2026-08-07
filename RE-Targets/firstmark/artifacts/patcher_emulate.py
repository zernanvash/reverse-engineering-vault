#!/usr/bin/env python3
"""
Patched binary emulator for first-mark.elf that replaces custom instructions
with standard RISC-V equivalents and traces register state.
"""
import sys
import struct

# Path setup
sys.path.insert(0, '/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts')
from emu_firstmark import RV32Emu, load_elf, REG_NAMES, REGS_A0, REGS_A1, REGS_A2, REGS_A3, REGS_S0, REGS_S1, REGS_RA, REGS_SP

ELF_PATH = '/home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf'

# Address to File Offset helper
def vaddr_to_offset(vaddr, segments):
    for seg in segments:
        if seg['vaddr'] <= vaddr < seg['vaddr'] + seg['filesz']:
            return seg['offset'] + (vaddr - seg['vaddr'])
    raise ValueError(f"vaddr 0x{vaddr:08x} not found in program headers")

def patch_binary(raw_elf_data, segments):
    patched_data = bytearray(raw_elf_data)
    
    # Patches: (PC, new_bytes, description)
    # OP_A at 0x200000d8: ADDI a0, a0, 0 = 0x00050513 -> LE bytes: 0x13, 0x05, 0x05, 0x00
    # OP_B at 0x200000dc: ADDI a0, a0, 0 = 0x00050513 -> LE bytes: 0x13, 0x05, 0x05, 0x00
    # OP_C at 0x200000e4: XOR a0, a0, a2 = 0x00c54533 -> LE bytes: 0x33, 0x45, 0xc5, 0x00
    # OP_D at 0x200000ec: XOR zero, a0, a3 = 0x00d50033 -> LE bytes: 0x33, 0x00, 0xd5, 0x00
    # BNEZ at 0x200000f0: NOP (ADDI x0, x0, 0) = 0x00000013 -> LE bytes: 0x13, 0x00, 0x00, 0x00
    
    patches = [
        (0x20000124, struct.pack('<I', 0x00050513), "OP_A -> ADDI a0, a0, 0"),
        (0x20000130, struct.pack('<I', 0x00050513), "OP_B -> ADDI a0, a0, 0"),
        (0x20000134, struct.pack('<I', 0x00c54533), "OP_C -> XOR a0, a0, a2"),
        (0x20000144, struct.pack('<I', 0x00d50033), "OP_D -> XOR zero, a0, a3"),
        (0x20000150, struct.pack('<I', 0x00000013), "BNEZ -> NOP"),
    ]
    
    print("=== Applying In-Memory Patches ===")
    for vaddr, new_bytes, desc in patches:
        offset = vaddr_to_offset(vaddr, segments)
        old_bytes = patched_data[offset:offset+4]
        patched_data[offset:offset+4] = new_bytes
        old_val = struct.unpack('<I', old_bytes)[0]
        new_val = struct.unpack('<I', new_bytes)[0]
        print(f"  [0x{vaddr:08x} (offset 0x{offset:04x})] {desc}")
        print(f"    Old bytes: 0x{old_val:08x} -> New bytes: 0x{new_val:08x}")
        
    return bytes(patched_data)

def decode_instruction(instr):
    opcode = instr & 0x7f
    if opcode == 0x13:  # OP-IMM (ADDI, etc.)
        rd = (instr >> 7) & 0x1f
        funct3 = (instr >> 12) & 7
        rs1 = (instr >> 15) & 0x1f
        imm = (instr >> 20) & 0xfff
        if imm & 0x800:
            imm -= 0x1000
        if funct3 == 0:
            if rd == 0 and rs1 == 0 and imm == 0:
                return "NOP"
            return f"ADDI {REG_NAMES[rd]}, {REG_NAMES[rs1]}, {imm}"
        elif funct3 == 7:
            return f"ANDI {REG_NAMES[rd]}, {REG_NAMES[rs1]}, {imm}"
    elif opcode == 0x33:  # OP (R-type)
        rd = (instr >> 7) & 0x1f
        funct3 = (instr >> 12) & 7
        rs1 = (instr >> 15) & 0x1f
        rs2 = (instr >> 20) & 0x1f
        funct7 = (instr >> 25) & 0x7f
        if funct3 == 4 and funct7 == 0:
            return f"XOR {REG_NAMES[rd]}, {REG_NAMES[rs1]}, {REG_NAMES[rs2]}"
        elif funct3 == 0 and funct7 == 0:
            return f"ADD {REG_NAMES[rd]}, {REG_NAMES[rs1]}, {REG_NAMES[rs2]}"
        elif funct3 == 0 and funct7 == 0x20:
            return f"SUB {REG_NAMES[rd]}, {REG_NAMES[rs1]}, {REG_NAMES[rs2]}"
    elif opcode == 0x03:  # LOAD
        rd = (instr >> 7) & 0x1f
        funct3 = (instr >> 12) & 7
        rs1 = (instr >> 15) & 0x1f
        imm = (instr >> 20) & 0xfff
        if imm & 0x800:
            imm -= 0x1000
        load_names = {0:'LB', 1:'LH', 2:'LW', 4:'LBU', 5:'LHU'}
        return f"{load_names.get(funct3, 'LOAD')} {REG_NAMES[rd]}, {imm}({REG_NAMES[rs1]})"
    elif opcode == 0x23:  # STORE
        funct3 = (instr >> 12) & 7
        rs1 = (instr >> 15) & 0x1f
        rs2 = (instr >> 20) & 0x1f
        imm11_5 = (instr >> 25) & 0x7f
        imm4_0 = (instr >> 7) & 0x1f
        imm = (imm11_5 << 5) | imm4_0
        if imm & 0x800:
            imm -= 0x1000
        store_names = {0:'SB', 1:'SH', 2:'SW'}
        return f"{store_names.get(funct3, 'STORE')} {REG_NAMES[rs2]}, {imm}({REG_NAMES[rs1]})"
    elif opcode == 0x63:  # BRANCH
        funct3 = (instr >> 12) & 7
        rs1 = (instr >> 15) & 0x1f
        rs2 = (instr >> 20) & 0x1f
        imm12 = (instr >> 31) & 1
        imm10_5 = (instr >> 25) & 0x3f
        imm4_1 = (instr >> 8) & 0x0f
        imm11 = (instr >> 7) & 1
        imm = (imm12 << 12) | (imm11 << 11) | (imm10_5 << 5) | (imm4_1 << 1)
        if imm & 0x1000:
            imm -= 0x2000
        b_names = {0:'BEQ', 1:'BNE', 4:'BLT', 5:'BGE', 6:'BLTU', 7:'BGEU'}
        return f"{b_names.get(funct3, 'BRANCH')} {REG_NAMES[rs1]}, {REG_NAMES[rs2]}, {imm}"
    elif opcode == 0x37:  # LUI
        rd = (instr >> 7) & 0x1f
        imm = instr & 0xfffff000
        return f"LUI {REG_NAMES[rd]}, 0x{imm>>12:x}"
    elif opcode == 0x17:  # AUIPC
        rd = (instr >> 7) & 0x1f
        imm = instr & 0xfffff000
        return f"AUIPC {REG_NAMES[rd]}, 0x{imm>>12:x}"
    elif opcode == 0x6f:  # JAL
        rd = (instr >> 7) & 0x1f
        return f"JAL {REG_NAMES[rd]}"
    elif opcode == 0x67:  # JALR
        rd = (instr >> 7) & 0x1f
        rs1 = (instr >> 15) & 0x1f
        imm = (instr >> 20) & 0xfff
        if imm & 0x800:
            imm -= 0x1000
        return f"JALR {REG_NAMES[rd]}, {imm}({REG_NAMES[rs1]})"
    return f"RAW (0x{instr:08x})"

def run_traced_emulator():
    entry, segments, elf_data = load_elf(ELF_PATH)
    patched_elf = patch_binary(elf_data, segments)
    
    # Initialize emulator with patched ELF data
    emu = RV32Emu(segments, patched_elf, entry)
    
    # Setup input buffer at 0x80000000 with ' keep your steel'
    input_str = b' keep your steel'
    buf_addr = 0x80000000
    for i, b in enumerate(input_str):
        emu.write_byte(buf_addr + i, b)
        
    # Setup caller registers for validate function:
    # validate signature / disassembly: a0 is input buffer pointer
    emu.set_reg(REGS_A0, buf_addr)
    emu.regs[REGS_SP] = 0x80100000
    emu.regs[REGS_RA] = 0x00000000  # Return address halts execution
    
    start_pc = 0x200000d0  # validate entry point
    end_pc = 0x20000178    # validate end point
    
    loop_start_pc = 0x20000110
    loop_end_pc = 0x20000150
    
    emu.pc = start_pc
    
    print("\n=== Execution Trace ===")
    print(f"{'PC':<10} | {'Bytes':<10} | {'Instruction':<28} | {'a0':<10} | {'a1':<10} | {'a2':<10} | {'a3':<10}")
    print("-" * 95)
    
    iteration = 0
    current_iter_logged = False
    
    while emu.pc is not None and emu.pc < end_pc:
        curr_pc = emu.pc
        instr_bytes = emu.read_word(curr_pc)
        disasm = decode_instruction(instr_bytes)
        
        # Check if we are inside the validation loop body
        if loop_start_pc <= curr_pc <= loop_end_pc:
            if curr_pc == loop_start_pc:
                iteration += 1
                print(f"\n--- Validation Loop Iteration {iteration}/16 ---")
            
            a0_val = emu.get_reg(REGS_A0)
            a1_val = emu.get_reg(REGS_A1)
            a2_val = emu.get_reg(REGS_A2)
            a3_val = emu.get_reg(REGS_A3)
            
            print(f"0x{curr_pc:08x} | 0x{instr_bytes:08x} | {disasm:<28} | 0x{a0_val:08x} | 0x{a1_val:08x} | 0x{a2_val:08x} | 0x{a3_val:08x}")
        else:
            # Outside validation loop body (prologue/epilogue)
            a0_val = emu.get_reg(REGS_A0)
            a1_val = emu.get_reg(REGS_A1)
            a2_val = emu.get_reg(REGS_A2)
            a3_val = emu.get_reg(REGS_A3)
            print(f"0x{curr_pc:08x} | 0x{instr_bytes:08x} | {disasm:<28} | 0x{a0_val:08x} | 0x{a1_val:08x} | 0x{a2_val:08x} | 0x{a3_val:08x}")

        if not emu.step():
            break
            
        # If at 0x20000150 (where BNE original branch back was), loop back to 0x20000110 for 16 iterations
        if curr_pc == 0x20000150 and iteration < 16:
            emu.pc = 0x20000110

    print("-" * 95)
    print("Execution completed.")
    print(f"Final Return Value (a0): 0x{emu.get_reg(REGS_A0):08x} ({emu.get_reg(REGS_A0)})")
    if emu.get_reg(REGS_A0) == 0:
        print("RESULT: SUCCESS (validate returned 0 - input accepted by patched binary!)")
    else:
        print(f"RESULT: FAILURE (validate returned {emu.get_reg(REGS_A0)})")

if __name__ == '__main__':
    run_traced_emulator()
