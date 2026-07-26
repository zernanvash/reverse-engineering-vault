#!/usr/bin/env python3
"""Test candidate flags in custom emulator with Veylen's Rune 3 implementation."""

import sys
sys.path.insert(0, '/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts')
from emu_firstmark import load_elf, RV32Emu

# Key tables
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]

# Stateful 3rd rune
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

# Candidate Rune 1 & Rune 2 implementations
def op_a_xor_not_k1(rs1_val, rs2_val):
    return (rs1_val ^ ~rs2_val) & 0xffffffff

def op_b_xor_k2(rs1_val, rs2_val):
    return (rs1_val ^ rs2_val) & 0xffffffff

def run_test(cand_bytes):
    reset_op_c()
    path = '/home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf'
    entry, segments, elf_data = load_elf(path)
    emu = RV32Emu(segments, elf_data, entry)
    
    emu.custom_op_a = op_a_xor_not_k1
    emu.custom_op_b = op_b_xor_k2
    emu.custom_op_c = veylen_op_c
    
    failures = []
    def check_d(rs1, rs2):
        if (rs1 & 0xff) != (rs2 & 0xff):
            failures.append((rs1 & 0xff, rs2 & 0xff))
            
    emu.custom_op_d = check_d
    
    for i, b in enumerate(cand_bytes):
        emu.write_byte(0x80000000 + i, b)
        
    emu.run(start_pc=0x200000d0, end_pc=0x20000154)
    return len(failures) == 0, failures

def main():
    word_list = [
        "HTB{v3yl3n_m4rr}",
        "HTB{v3yl3ns_v0w}",
        "HTB{f1rs7_m4rk}",
        "HTB{f1rs7m4rk}",
        "HTB{s70n3_w17n3ss}",
        "HTB{k33p_y0ur_st3l}",
    ]
    
    for w in word_list:
        if len(w) == 16:
            ok, fails = run_test(w.encode('ascii'))
            print(f"Testing '{w}': PASS={ok}, fail_count={len(fails)}")

if __name__ == "__main__":
    main()
