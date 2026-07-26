#!/usr/bin/env python3
"""Pure Python SPN Cipher Inversion for the_cinder_engine."""

from pwn import ELF

def gf2_matrix_inverse_32(linear_deps):
    """Compute exact 32x32 binary inverse matrix over GF(2)."""
    # Build 32 rows as 64-bit integers: high 32 bits = equation mask, low 32 bits = identity mask
    aug = []
    for j in range(32):
        row_mask = 0
        for idx in linear_deps[j]:
            row_mask |= (1 << (31 - idx))
        row = (row_mask << 32) | (1 << (31 - j))
        aug.append(row)
        
    # Gaussian elimination over GF(2)
    for i in range(32):
        bit_col = 63 - i
        pivot = -1
        for r in range(i, 32):
            if (aug[r] >> bit_col) & 1:
                pivot = r
                break
        if pivot == -1:
            raise ValueError(f"Matrix not invertible at column {i}")
        if pivot != i:
            aug[i], aug[pivot] = aug[pivot], aug[i]
            
        for r in range(32):
            if r != i and ((aug[r] >> bit_col) & 1):
                aug[r] ^= aug[i]
                
    # Extract inverse matrix rows (low 32 bits of each augmented row)
    inv_matrix = []
    for r in range(32):
        inv_mask = aug[r] & 0xffffffff
        inv_row = [(inv_mask >> (31 - c)) & 1 for c in range(32)]
        inv_matrix.append(inv_row)
        
    return inv_matrix

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    # 1. Extract linear parity equations from disassembly
    linear_equations = []
    
    pc = 0x0070
    regs = [0] * 16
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
            regs[rD] = regs[rA]
        elif op == 0x3a: # MOVI
            regs[rD] = imm16
        elif op == 0x52: # XOR
            regs[rD] = regs[rA] ^ regs[rB]
        elif op == 0xc4: # LOADB
            addr = (regs[rA] + imm16) & 0xff
            regs[rD] = mem[addr]
        elif op == 0xc5: # STOREB
            addr = (regs[rA] + imm16) & 0xff
            mem[addr] = regs[rD]
            
        pc += 4

    for j in range(32):
        deps = mem[0x80 + j]
        linear_equations.append(sorted(list(deps)))

    print("Extracted 32 linear mixing equations.")
    M_inv = gf2_matrix_inverse_32(linear_equations)
    print("Successfully inverted 32x32 linear matrix M over GF(2)!")

    # 2. S-Box table at ROM offset 0x10c4 (256 bytes)
    sbox_table = rom_bytes[0x10c4 : 0x10c4 + 256]
    inv_sbox = {val: idx for idx, val in enumerate(sbox_table)}
    
    # 3. Target ciphertext at ROM offset 0x12e4 (32 bytes)
    target_ciphertext = list(rom_bytes[0x12e4 : 0x12e4 + 32])
    
    # 4. 9 Round Keys at 0x11c4 + r * 32
    round_keys = [list(rom_bytes[0x11c4 + r * 32 : 0x11c4 + (r + 1) * 32]) for r in range(9)]
    
    # Reverse 9 SPN rounds:
    state = list(target_ciphertext)
    
    for r in reversed(range(9)):
        rk = round_keys[r]
        
        # Step 1: Invert M
        prev_sbox_out = [0] * 32
        for i in range(32):
            val = 0
            for j in range(32):
                if M_inv[i][j] == 1:
                    val ^= state[j]
            prev_sbox_out[i] = val
            
        # Step 2: Invert SBOX and XOR key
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
