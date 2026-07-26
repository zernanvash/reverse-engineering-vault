#!/usr/bin/env python3
"""Pure Python 9-Round SPN Solver for the_cinder_engine using pure bitmask matrix inversion over GF(2)."""

from pwn import ELF

def gf2_matrix_inverse(matrix):
    n = len(matrix)
    # Convert rows to 64-bit integer bitmasks: high 32 bits = row, low 32 bits = identity row
    aug = [(matrix[i] << n) | (1 << (n - 1 - i)) for i in range(n)]
    
    for i in range(n):
        bit_col = 2 * n - 1 - i
        pivot = -1
        for r in range(i, n):
            if (aug[r] >> bit_col) & 1:
                pivot = r
                break
        if pivot == -1:
            raise ValueError(f"Matrix not invertible at column {i}")
        if pivot != i:
            aug[i], aug[pivot] = aug[pivot], aug[i]
            
        for r in range(n):
            if r != i and ((aug[r] >> bit_col) & 1):
                aug[r] ^= aug[i]
                
    inv_matrix = []
    mask = (1 << n) - 1
    for r in range(n):
        inv_row_bits = aug[r] & mask
        row = [(inv_row_bits >> (n - 1 - c)) & 1 for c in range(n)]
        inv_matrix.append(row)
        
    return inv_matrix

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    # 1. S-Box table at ROM offset 0x10c4 (256 bytes)
    sbox_table = rom_bytes[0x10c4 : 0x10c4 + 256]
    inv_sbox = {val: idx for idx, val in enumerate(sbox_table)}
    
    # 2. Extract linear parity transformation matrix M (32x32 matrix over GF(2))
    pc = 0x0070
    regs = [set() for _ in range(16)]
    mem = [set() for _ in range(256)]
    
    for i in range(32):
        mem[i] = {i}
        
    while pc < 0x0510:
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
            # If rA is used, calculate address from rA or imm16
            regs[rD] = mem[addr].copy()
        elif op == 0xc5: # STOREB
            addr = imm16 & 0xff
            mem[addr] = regs[rD].copy()
            
        pc += 4

    # Extract 32x32 rows from mem[0x80 .. 0x9f]
    matrix_rows = []
    for j in range(32):
        deps = mem[0x80 + j]
        mask_val = 0
        for i in range(32):
            if i in deps:
                mask_val |= (1 << (31 - i))
        matrix_rows.append(mask_val)

    # Invert matrix over GF(2)
    M_inv = gf2_matrix_inverse(matrix_rows)
    print("Successfully inverted 32x32 linear mixing matrix M over GF(2)!")

    # 3. Expected target ciphertext at ROM offset 0x12e4 (32 bytes)
    target_ciphertext = list(rom_bytes[0x12e4 : 0x12e4 + 32])
    
    # 4. 9 Round Keys at ROM offsets 0x11c4 + r * 32
    round_keys = [list(rom_bytes[0x11c4 + r * 32 : 0x11c4 + (r + 1) * 32]) for r in range(9)]
    
    # Reverse 9 rounds of SPN:
    state = list(target_ciphertext)
    
    for r in reversed(range(9)):
        rk = round_keys[r]
        
        # Step 1: Invert linear matrix M
        prev_state_after_sbox = [0] * 32
        for i in range(32):
            val = 0
            for j in range(32):
                if M_inv[i][j] == 1:
                    val ^= state[j]
            prev_state_after_sbox[i] = val
            
        # Step 2: Invert S-Box & XOR key
        prev_state = []
        for i in range(32):
            un_sbox = inv_sbox[prev_state_after_sbox[i]]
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
