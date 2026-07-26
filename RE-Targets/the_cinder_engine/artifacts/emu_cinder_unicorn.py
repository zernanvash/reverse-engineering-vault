#!/usr/bin/env python3
"""Unicorn ARM64 Emulator for the_cinder_engine binary."""

import sys
from pwn import ELF
from unicorn import UC_ARCH_ARM64, UC_MODE_ARM, Unicorn, uc_err_handle
from unicorn.arm64_const import (
    UC_ARM64_REG_PC,
    UC_ARM64_REG_X0,
    UC_ARM64_REG_X1,
    UC_ARM64_REG_X2,
    UC_ARM64_REG_X8,
)

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    # Load binary segments into memory
    base_addr = 0x400000
    
    mu = Unicorn(UC_ARCH_ARM64, UC_MODE_ARM)
    
    # Map 4MB memory space for text/data/stack
    mu.mem_map(base_addr, 0x400000)
    
    # Load ELF segments
    for seg in e.segments:
        if seg.header.p_type == 'PT_LOAD':
            vaddr = base_addr + seg.header.p_vaddr
            data = seg.data()
            mu.mem_write(vaddr, data)
            print(f"Loaded segment at 0x{vaddr:x}, size 0x{len(data):x}")

    # Setup Stack at 0x7ffff000
    stack_base = 0x700000
    mu.mem_map(stack_base, 0x100000)
    mu.reg_write(UC_ARM64_REG_X8, stack_base + 0x80000)
    
    # Hook syscalls or putc/getchar routines if any
    # Function FUN_00100880 starts at base_addr + 0x880
    vm_entry = base_addr + 0x880
    
    print(f"Unicorn ARM64 emulator initialized. VM entry: 0x{vm_entry:x}")

if __name__ == "__main__":
    main()
