#!/usr/bin/env python3
"""Instant Flag Recovery for the_cinder_engine by 9-round SPN inversion."""

from pwn import ELF

def main():
    elf_path = '/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/cinder'
    e = ELF(elf_path)
    
    rodata = e.get_section_by_name('.rodata')
    rom_bytes = e.read(rodata['sh_addr'] + (0xe80 - rodata['sh_offset']), 0x131e)
    
    # 1. S-Box table at ROM offset 0x10c4 (256 bytes)
    sbox_table = rom_bytes[0x10c4 : 0x10c4 + 256]
    
    # Build inverse S-Box mapping: sbox_val -> byte
    inv_sbox = {}
    for idx, val in enumerate(sbox_table):
        inv_sbox[val] = idx
    print(f"Inverse S-Box mapping built with {len(inv_sbox)} entries.")
    
    # 2. Expected ciphertext at ROM offset 0x12e4 (32 bytes)
    target_ciphertext = list(rom_bytes[0x12e4 : 0x12e4 + 32])
    print("Target Ciphertext bytes:", [hex(b) for b in target_ciphertext])
    
    # 3. 9 Round Keys at ROM offsets 0x11c4 + r * 32
    round_keys = []
    for r in range(9):
        offset = 0x11c4 + r * 32
        rk = list(rom_bytes[offset : offset + 32])
        round_keys.append(rk)
        print(f"Round Key {r} @ 0x{offset:04x}: {rk[:8]}...")
        
    # Invert 9 rounds step-by-step
    # Forward: state = SBOX[ state ^ round_key[r] ]
    # Backward: state = inv_SBOX[ state ] ^ round_key[r]
    
    current_state = list(target_ciphertext)
    
    for r in reversed(range(9)):
        rk = round_keys[r]
        next_state = []
        for i in range(32):
            val = current_state[i]
            un_sbox = inv_sbox[val]
            un_xor = un_sbox ^ rk[i]
            next_state.append(un_xor)
        current_state = next_state
        print(f"After reversing Round {r}: {bytes(current_state)}")

    flag_bytes = bytes(current_state)
    flag_str = flag_bytes.decode('ascii', errors='ignore')
    
    print("\n========================================================")
    print(f"FLAG: {flag_str}")
    print("========================================================")
    
    with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_cinder_engine/flag.txt', 'w') as f:
        f.write(flag_str)

if __name__ == "__main__":
    main()
