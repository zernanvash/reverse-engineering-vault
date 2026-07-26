#!/usr/bin/env python3
"""
Solver for the_cinder_engine (ARM64 PIE ELF custom SPN VM).
Reverses the 8-layer SPN transformation over GF(2) and verifies with forward simulation.
"""

import os
import sys

def invert_gf2_matrix(matrix):
    """Invert 32x32 binary matrix over GF(2) using Gaussian elimination."""
    n = 32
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
                
    inv_M = []
    for r in range(n):
        inv_row_bits = aug[r] & 0xffffffff
        inv_row = [(inv_row_bits >> (31 - c)) & 1 for c in range(n)]
        inv_M.append(inv_row)
        
    return inv_M

def solve():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    target_dir = os.path.abspath(os.path.join(script_dir, ".."))
    binary_path = os.path.join(target_dir, "cinder")
    
    with open(binary_path, "rb") as f:
        f.seek(0xe80)
        rom_bytes = f.read(0x131e)
        
    # 1. S-Box table at ROM offset 0x10c4 (256 bytes)
    sbox_table = rom_bytes[0x10c4 : 0x10c4 + 256]
    inv_sbox = {val: idx for idx, val in enumerate(sbox_table)}
    
    # 2. Extract 32x32 GF(2) linear mixing matrix M from bytecode execution PC 0x0070..0x1070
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

    M = [[0] * 32 for _ in range(32)]
    for r in range(32):
        for c in stores[r]:
            M[r][c] = 1
            
    # Invert linear mixing matrix M over GF(2)
    inv_M = invert_gf2_matrix(M)
    
    # 3. Target ciphertext at ROM offset 0x12e4 (32 bytes)
    target = list(rom_bytes[0x12e4 : 0x12e4 + 32])
    
    # 4. Round keys at ROM offset 0x11c4 (K0..K8 x 32 bytes)
    round_keys = [list(rom_bytes[0x11c4 + r * 32 : 0x11c4 + (r + 1) * 32]) for r in range(9)]
    
    # 5. Output XOR mask at ROM offset 0x1304 (26 bytes)
    output_xor = rom_bytes[0x1304 : 0x1304 + 26]
    
    # Reversal: exact 8 SPN rounds (k = 8 down to 1)
    # Target state -> XOR Kk -> inv_M -> inv_SBOX
    state = list(target)
    for k in range(8, 0, -1):
        rk = round_keys[k]
        # Undo AddRoundKey
        state = [state[i] ^ rk[i] for i in range(32)]
        
        # Undo Linear Mixing (inv_M)
        prev_state = [0] * 32
        for i in range(32):
            val = 0
            for j in range(32):
                if inv_M[i][j]:
                    val ^= state[j]
            prev_state[i] = val
        state = prev_state
        
        # Undo S-Box Substitution
        state = [inv_sbox[state[i]] for i in range(32)]
        
    # Undo initial AddRoundKey (K0)
    recovered_input = bytes([state[i] ^ round_keys[0][i] for i in range(32)])
    print(f"[+] Recovered 32-byte VM Input: {recovered_input.hex()}")
    
    # 6. Forward-verification: run exact forward SPN model
    fwd_state = [recovered_input[i] ^ round_keys[0][i] for i in range(32)]
    for k in range(1, 9):
        # S-Box
        fwd_state = [sbox_table[fwd_state[i]] for i in range(32)]
        # Linear Mixing M
        next_state = [0] * 32
        for i in range(32):
            val = 0
            for j in range(32):
                if M[i][j]:
                    val ^= fwd_state[j]
            next_state[i] = val
        fwd_state = next_state
        # AddRoundKey Kk
        rk = round_keys[k]
        fwd_state = [fwd_state[i] ^ rk[i] for i in range(32)]
        
    if fwd_state == target:
        print("[+] Forward Verification: PASS (Forward SPN output matches ROM target byte-for-byte)")
    else:
        print("[-] Forward Verification: FAIL (State mismatch)")
        assert fwd_state == target, "Forward verification failed!"
        
    # 7. Compute flag: input[i] XOR output_xor[i] for 26 bytes
    flag_bytes = bytes([recovered_input[i] ^ output_xor[i] for i in range(26)])
    flag_str = flag_bytes.decode("ascii", errors="ignore")
    
    print("\n" + "=" * 56)
    print(f"FLAG: {flag_str}")
    print("=" * 56)
    
    flag_file_path = os.path.join(target_dir, "flag.txt")
    with open(flag_file_path, "w") as f:
        f.write(flag_str)
    print(f"[+] Written flag to {flag_file_path}")

if __name__ == "__main__":
    solve()
