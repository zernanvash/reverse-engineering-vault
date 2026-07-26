#!/usr/bin/env python3
"""Exhaustive search for Rune 1 and Rune 2 operations that produce printable flags."""

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

# Invert OP_B: given a0_in_c[i], returns intermediate a0_after_a
def invert_op_b(target_b, k2, txt, idx, mode):
    if mode == 0: return target_b ^ k2
    if mode == 1: return (target_b - k2) & 0xff
    if mode == 2: return (target_b + k2) & 0xff
    if mode == 3: return (k2 - target_b) & 0xff
    if mode == 4: return target_b ^ txt
    if mode == 5: return target_b ^ txt ^ k2
    if mode == 6: return target_b ^ ((idx * 13) & 0xff)
    if mode == 7: return target_b ^ txt ^ ((idx * 13) & 0xff)
    if mode == 8: return target_b ^ (1 << (k2 & 7))
    if mode == 9: s = k2 & 7; return (((target_b >> s) | (target_b << (8 - s)))) & 0xff if s!=0 else target_b
    if mode == 10: s = k2 & 7; return (((target_b << s) | (target_b >> (8 - s)))) & 0xff if s!=0 else target_b
    return target_b

# Invert OP_A: given a0_after_a, returns flag[i]
def invert_op_a(inter_a, k1, txt, idx, mode):
    if mode == 0: return inter_a ^ k1
    if mode == 1: return inter_a ^ (~k1 & 0xff)
    if mode == 2: return (inter_a - k1) & 0xff
    if mode == 3: return (inter_a + k1) & 0xff
    if mode == 4: return (k1 - inter_a) & 0xff
    if mode == 5: return inter_a ^ txt
    if mode == 6: return inter_a ^ txt ^ k1
    if mode == 7: return inter_a ^ ((idx * 13) & 0xff)
    if mode == 8: return inter_a ^ (1 << (k1 & 7))
    if mode == 9: s = k1 & 7; return (((inter_a >> s) | (inter_a << (8 - s)))) & 0xff if s!=0 else inter_a
    if mode == 10: s = k1 & 7; return (((inter_a << s) | (inter_a >> (8 - s)))) & 0xff if s!=0 else inter_a
    return inter_a

def main():
    print("Searching for OP_A / OP_B inversion modes...")
    found = 0
    
    for mode_b in range(12):
        for mode_a in range(12):
            flag_bytes = []
            for i in range(16):
                k1 = key1[i] & 7
                k2 = key2[i]
                txt = text[i]
                target_b = a0_in_c[i]
                
                inter_a = invert_op_b(target_b, k2, txt, i, mode_b)
                inp = invert_op_a(inter_a, k1, txt, i, mode_a)
                flag_bytes.append(inp)
                
            res = bytes(flag_bytes)
            if res.startswith(b"HTB{") or res.endswith(b"}"):
                found += 1
                try:
                    asc = res.decode('ascii')
                    print(f"[FOUND #{found}] Mode_A={mode_a}, Mode_B={mode_b} -> {asc}")
                except:
                    print(f"[FOUND #{found}] Mode_A={mode_a}, Mode_B={mode_b} -> {res}")

    print(f"Total matching flag modes found: {found}")

if __name__ == "__main__":
    main()
