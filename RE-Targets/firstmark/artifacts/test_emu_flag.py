#!/usr/bin/env python3
"""Run first-mark.elf in custom emulator with Veylen Marr's 3rd Rune implementation."""

import sys
sys.path.insert(0, '/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts')
from emu_firstmark import load_elf, RV32Emu

# Key tables
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]

# Stateful 3rd rune global variables
c_state = 0xa5
c_carry = 0

def reset_op_c():
    global c_state, c_carry
    c_state = 0xa5
    c_carry = 0

def veylen_op_c(a0_val, a2_val):
    global c_state, c_carry
    out = (a0_val ^ c_state ^ c_carry) & 0xffffffff
    new_carry = (a0_val & c_state) & 0xffffffff
    new_state = out
    c_state = new_state
    c_carry = new_carry
    return out

def simple_op_a(rs1_val, rs2_val):
    return (rs1_val ^ ~rs2_val) & 0xffffffff

def simple_op_b(rs1_val, rs2_val):
    return (rs1_val ^ rs2_val) & 0xffffffff

op_d_failures = []
def veylen_op_d(rs1_val, rs2_val):
    match = (rs1_val & 0xff) == (rs2_val & 0xff)
    if not match:
        op_d_failures.append((rs1_val & 0xff, rs2_val & 0xff))

def run_with_input(flag_bytes):
    global op_d_failures
    op_d_failures = []
    reset_op_c()
    
    path = '/home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf'
    entry, segments, elf_data = load_elf(path)
    emu = RV32Emu(segments, elf_data, entry)
    
    emu.custom_op_a = simple_op_a
    emu.custom_op_b = simple_op_b
    emu.custom_op_c = veylen_op_c
    emu.custom_op_d = veylen_op_d
    
    # Write input buffer at 0x80000000
    for i, b in enumerate(flag_bytes):
        emu.write_byte(0x80000000 + i, b)
        
    try:
        emu.run(start_pc=0x200000d0, end_pc=0x20000154)
    except Exception as e:
        print("Emu error:", e)
        
    return len(op_d_failures) == 0, op_d_failures

def main():
    print("Testing custom emulator with Veylen's 3rd Rune...")
    test_input = b"HTB{test_flag12}"
    ok, fails = run_with_input(test_input)
    print(f"Test run with {test_input}: OK={ok}, failures={fails}")

if __name__ == "__main__":
    main()
