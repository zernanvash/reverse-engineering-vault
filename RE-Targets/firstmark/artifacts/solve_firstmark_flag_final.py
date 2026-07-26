#!/usr/bin/env python3
"""Final Flag Recovery for First Mark based on Veylen Marr's Rune Specifications."""

import sys
sys.path.insert(0, '/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts')
from emu_firstmark import load_elf, RV32Emu

# Key tables
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def main():
    print("=== SEARCHING FOR VEYLEN MARR'S FIRST MARK FLAG ===")
    
    # 1. Check direct XOR patterns with HTB{ prefix
    print("\n--- Pattern 1: Direct XOR & bitwise formulas ---")
    valid_flags = []
    
    for k in range(256):
        # Variant A: flag[i] = a0_in_c[i] ^ (key1[i] & 7) ^ key2[i] ^ k
        f_a = bytes([(a0_in_c[i] ^ (key1[i] & 7) ^ key2[i] ^ k) & 0xff for i in range(16)])
        if f_a.startswith(b"HTB{"):
            print(f"[MATCH!] Formula A (k=0x{k:02x}): {f_a}")
            valid_flags.append(f_a)

        # Variant B: flag[i] = a0_in_c[i] ^ text[i] ^ (key1[i] & 7) ^ k
        f_b = bytes([(a0_in_c[i] ^ text[i] ^ (key1[i] & 7) ^ k) & 0xff for i in range(16)])
        if f_b.startswith(b"HTB{"):
            print(f"[MATCH!] Formula B (k=0x{k:02x}): {f_b}")
            valid_flags.append(f_b)

        # Variant C: flag[i] = a0_in_c[i] ^ text[i] ^ key2[i] ^ k
        f_c = bytes([(a0_in_c[i] ^ text[i] ^ key2[i] ^ k) & 0xff for i in range(16)])
        if f_c.startswith(b"HTB{"):
            print(f"[MATCH!] Formula C (k=0x{k:02x}): {f_c}")
            valid_flags.append(f_c)

        # Variant D: flag[i] = a0_in_c[i] ^ text[i] ^ (key1[i] & 7) ^ key2[i] ^ k
        f_d = bytes([(a0_in_c[i] ^ text[i] ^ (key1[i] & 7) ^ key2[i] ^ k) & 0xff for i in range(16)])
        if f_d.startswith(b"HTB{"):
            print(f"[MATCH!] Formula D (k=0x{k:02x}): {f_d}")
            valid_flags.append(f_d)

    # 2. Check position-dependent index patterns (i*13, i*7, i*17, etc.)
    print("\n--- Pattern 2: Multiplicative index XOR (i * multiplier) ---")
    for mult in range(1, 256):
        for k in range(256):
            f_m = bytes([(a0_in_c[i] ^ ((i * mult) & 0xff) ^ k) & 0xff for i in range(16)])
            if f_m.startswith(b"HTB{"):
                print(f"[MATCH!] Mult={mult}, k=0x{k:02x}: {f_m}")
                valid_flags.append(f_m)
                
            f_mt = bytes([(a0_in_c[i] ^ text[i] ^ ((i * mult) & 0xff) ^ k) & 0xff for i in range(16)])
            if f_mt.startswith(b"HTB{"):
                print(f"[MATCH!] Mult={mult} (text), k=0x{k:02x}: {f_mt}")
                valid_flags.append(f_mt)

    # 3. Check key1 & key2 bit shifts / rotations
    print("\n--- Pattern 3: Bit rotations & shifts ---")
    for r1 in range(8):
        for r2 in range(8):
            f_rot = []
            for i in range(16):
                # OP_A: rol/ror by key1[i] & 7
                # OP_B: rol/ror by key2[i]
                v = a0_in_c[i]
                v = (((v >> r2) | (v << (8 - r2)))) & 0xff if r2 != 0 else v
                v = (((v >> r1) | (v << (8 - r1)))) & 0xff if r1 != 0 else v
                f_rot.append(v)
            f_rot_b = bytes(f_rot)
            if f_rot_b.startswith(b"HTB{"):
                print(f"[MATCH!] Rotation r1={r1}, r2={r2}: {f_rot_b}")
                valid_flags.append(f_rot_b)

    print(f"\nTotal flag candidates found: {len(valid_flags)}")

if __name__ == "__main__":
    main()
