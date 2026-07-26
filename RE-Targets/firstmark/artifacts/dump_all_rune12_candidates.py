#!/usr/bin/env python3
"""Print all flag candidate strings for all (mode_a, mode_b) pairs."""

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]
key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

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
    return target_b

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
    return inter_a

def main():
    printable_matches = []
    for mode_b in range(9):
        for mode_a in range(9):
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
            asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in res)
            if all(32 <= b < 127 for b in res):
                printable_matches.append((asc, mode_a, mode_b))
                print(f"[ALL-PRINTABLE] Mode_A={mode_a}, Mode_B={mode_b} -> {asc}")
            else:
                print(f"Mode_A={mode_a} Mode_B={mode_b} -> {asc} | {res.hex()}")

    print(f"\nTotal all-printable flag candidates: {len(printable_matches)}")

if __name__ == "__main__":
    main()
