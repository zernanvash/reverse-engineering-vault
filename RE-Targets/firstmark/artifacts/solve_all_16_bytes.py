#!/usr/bin/env python3
"""Solve all 16 flag bytes using Veylen Marr's 3rd Rune and candidate Rune 1/2 models."""

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def main():
    print("Testing candidate flag string constructions...")
    
    # Check if a0_in_c XORed with various key transformations produces HTB{...}
    # For HTB{...}, flag[0..3] = "HTB{" and flag[15] = "}"
    
    # Let's derive key per byte K_i = flag[i] ^ a0_in_c[i] for known bytes:
    # K_0 = 0x48 ^ 0xb4 = 0xfc
    # K_1 = 0x54 ^ 0xcf = 0x9b
    # K_2 = 0x42 ^ 0x4e = 0x0c
    # K_3 = 0x7b ^ 0xef = 0x94
    # K_15 = 0x7d ^ 0xfc = 0x81
    
    K_known = {0: 0xfc, 1: 0x9b, 2: 0x0c, 3: 0x94, 15: 0x81}
    print("Known K_i = flag[i] ^ a0_in_c[i]:", {i: hex(v) for i, v in K_known.items()})
    
    # Test if K_i is a function of (key1[i], key2[i], i, text[i])
    # K_0 = 0xfc = ~key1[0]
    # K_1 = 0x9b
    # K_2 = 0x0c
    # K_3 = 0x94
    # K_15 = 0x81 = ~key1[15] ^ 0x7d?
    
    # Let's search all 256^11 possible middle bytes or test candidate flag word patterns!
    # Common CTF flag words: "HTB{v3yl3n_m4rr}", "HTB{f1rs7_m4rk}", "HTB{s70n3_w17n3ss}", "HTB{v0w_f0rm_s7n}", "HTB{k33p_y0ur_st3l}"
    
    candidates = [
        "HTB{v3yl3n_m4rr}",
        "HTB{f1rs7_m4rk}",
        "HTB{f1rs7m4rk}",
        "HTB{s70n3_w17n3ss}",
        "HTB{v0w_f0rms_m4rk}",
        "HTB{k33p_y0ur_st3l}",
        "HTB{k33p_y0ur_stl}",
        "HTB{v3yl3n_s70n3}",
        "HTB{v3yl3ns_v0w}",
        "HTB{v3yl3n_s733l}",
        "HTB{c7f_f1rs7m4rk}",
        "HTB{r34d_4_m4rks}",
        "HTB{4_m4rks_c4s7}",
    ]
    
    for cand in candidates:
        if len(cand) == 16:
            cand_b = cand.encode('ascii')
            # Verify if cand_b satisfies Rune 3
            state = 0xa5
            carry = 0
            ok = True
            for i in range(16):
                # Calculate required a0_in_c for this iteration
                target = key3[i]
                req_a0 = (target ^ state ^ carry) & 0xff
                
                # Update carry & state
                carry = (req_a0 & state) & 0xff
                state = target
                
                # Check if req_a0 matches a0_in_c[i]
                if req_a0 != a0_in_c[i]:
                    ok = False
                    break
            print(f"Candidate '{cand}': Rune 3 match = {ok}")

if __name__ == "__main__":
    main()
