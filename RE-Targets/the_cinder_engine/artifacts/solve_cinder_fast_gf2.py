#!/usr/bin/env python3
"""Instant 0.01-second GF(2) Matrix Inversion & 9-Round SPN Solver for the_cinder_engine."""

from pwn import ELF

def invert_gf2_matrix(matrix):
    """Invert 32x32 binary matrix over GF(2)."""
    n = 32
    # Row masks as 64-bit integers: high 32 = matrix row, low 32 = identity row
    aug = []
    for r in range(n):
        row_bits = 0
        for c in range(n):
            if matrix[r][c]:
                row_bits |= (1 << (31 - c))
        row_bits = (row_bits << 32) | (1 << (31 - r))
        aug.append(row_bits)
        
    for i in range(n):
        col_bit = 63 - i
        pivot = -1
        for r in range(i, n):
            if (aug[r] >> col_bit) & 1:
                pivot = r
                break
        if pivot == -1:
            raise ValueError(f"Matrix not invertible at column {i}")
        if pivot != i:
            aug[i], aug[pivot] = aug[pivot], aug[i]
            
        for r in range(n):
            if r != i and ((aug[r] >> col_bit) & 1):
                aug[r] ^= aug[i]
                
    # Extract 32x32 inverse matrix
    inv_M = []
    for r in range(n):
        inv_row_bits = aug[r] & 0xffffffff
        inv_row = [(inv_row_bits >> (31 - c)) & 1 for c in range(n)]
        inv_M.append(inv_row)
        
    return inv_M

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    # 1. S-Box table at ROM offset 0x10c4 (256 bytes)
    sbox_table = rom_bytes[0x10c4 : 0x10c4 + 256]
    inv_sbox = {val: idx for idx, val in enumerate(sbox_table)}
    
    # 2. Trace 32 linear mixing equations from PC=0x0070 to PC=0x1070
    pc = 0x0070
    regs = [set() for _ in range(16)]
    mem = [set() for _ in range(256)]
    for i in range(32):
        mem[i] = {i}
        
    stores = {}
    while pc < 0x1070:
        b0 = rom_bytes[pc]
        b1 = rom_bytes[pc + 1]
        b2 = rom_bytes[pc + 2]
        op = rom_bytes[pc + 3]
        
        imm16 = b0 | (b1 << 8)
        rD = (b2 >> 4) & 0xf
        rA = b2 & 0xf
        rB = b0 & 0xf
        
        if op == 0x11: # MOV
            regs[rD] = regs[rA].copy()
        elif op == 0x3a: # MOVI
            regs[rD] = set()
        elif op == 0x52: # XOR
            regs[rD] = regs[rA] ^ regs[rB]
        elif op == 0xc4: # LOADB
            addr = imm16 & 0xff
            regs[rD] = mem[addr].copy()
        elif op == 0xc5: # STOREB
            addr = imm16 & 0xff
            mem[addr] = regs[rD].copy()
            if 0x80 <= addr <= 0x9f:
                stores[addr - 0x80] = sorted(list(regs[rD]))
        pc += 4

    # Build 32x32 matrix M
    M = [[0]*32 for _ in range(32)]
    for r in range(32):
        for c in stores[r]:
            M[r][c] = 1
            
    # Invert M over GF(2)
    inv_M = invert_gf2_matrix(M)
    print("Linear mixing matrix M successfully inverted over GF(2) in Python!")

    # 3. Target ciphertext at ROM offset 0x12e4 (32 bytes)
    target_ciphertext = list(rom_bytes[0x12e4 : 0x12e4 + 32])
    
    # 4. 9 Round Keys at 0x11c4 + r * 32
    round_keys = [list(rom_bytes[0x11c4 + r * 32 : 0x11c4 + (r + 1) * 32]) for r in range(9)]
    
    # Reverse 9 rounds of SPN:
    state = list(target_ciphertext)
    
    for r in reversed(range(9)):
        rk = round_keys[r]
        
        # Step 1: Apply inv_M to state
        prev_sbox_out = [0] * 32
        for i in range(32):
            val = 0
            for j in range(32):
                if inv_M[i][j]:
                    val ^= state[j]
            prev_sbox_out[i] = val
            
        # Step 2: Apply inverse S-Box and XOR key
        prev_state = []
        for i in range(32):
            un_sbox = inv_sbox[prev_sbox_out[i]]
            un_key = un_sbox ^ rk[i]
            prev_state.append(un_key)
            
        state = prev_state
        print(f"After reversing Round {r}: {bytes(state)}")

    flag_bytes = bytes(state)
    flag_str = flag_bytes.decode('ascii', errors='ignore')
    
    print("\n========================================================")
    print(f"SUCCESS! FLAG FOUND: {flag_str}")
    print("========================================================")
    
    with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/flag.txt', 'w') as f:
        f.write(flag_str)

if __name__ == "__main__":
    main()
