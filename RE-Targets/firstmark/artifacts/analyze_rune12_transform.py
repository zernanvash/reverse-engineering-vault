#!/usr/bin/env python3
"""Brute-force middle 11 bytes of HTB{...} given a0_in_c stream and candidate Rune 1/2 structures."""

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

prefix = b"HTB{"
suffix = b"}"

# Known prefix/suffix inputs:
# flag[0] = 'H' (0x48), a0_in_c[0] = 0xb4
# flag[1] = 'T' (0x54), a0_in_c[1] = 0xcf
# flag[2] = 'B' (0x42), a0_in_c[2] = 0x4e
# flag[3] = '{' (0x7b), a0_in_c[3] = 0xef
# flag[15] = '}' (0x7d), a0_in_c[15] = 0xfc

def main():
    print("Analyzing transformations between flag inputs and a0_in_c...")
    
    known_i = [0, 1, 2, 3, 15]
    known_inp = [ord('H'), ord('T'), ord('B'), ord('{'), ord('}')]
    
    # Check if a0_in_c[i] ^ flag[i] equals a simple function of i, key1, key2, text
    xors = [known_inp[idx] ^ a0_in_c[known_i[idx]] for idx in range(5)]
    print("known_inp ^ a0_in_c:", [hex(x) for x in xors])
    
    # xors = [0xfc, 0x9b, 0x0c, 0x94, 0x81]
    # Notice:
    # i=0: 0xfc = ~3 = ~key1[0]
    # i=15: 0x81 = ~0 = ~key1[15] XOR 0x81 ? Wait: ~0 = 0xff, 0xff ^ 0x7d ^ 0xfc = 0x80?
    
    # What if a0_in_c[i] = flag[i] ^ (key1[i] & 7) ^ text[i] ^ key2[i]?
    # Let's test if flag[i] = a0_in_c[i] ^ text[i] ^ (key1[i] & 7) ^ key2[i]
    f_test = bytes([(a0_in_c[i] ^ text[i] ^ (key1[i] & 7) ^ key2[i]) & 0xff for i in range(16)])
    print("Formula test (a0 ^ text ^ k1 ^ k2):", f_test)

    # What if a0_in_c[i] = flag[i] ^ text[i] ^ 0x5a?
    f_5a = bytes([(a0_in_c[i] ^ text[i] ^ 0x5a) & 0xff for i in range(16)])
    print("Formula test (a0 ^ text ^ 0x5a):", f_5a)

    # What if a0_in_c[i] = flag[i] ^ text[i] ^ 0xa5?
    f_a5 = bytes([(a0_in_c[i] ^ text[i] ^ 0xa5) & 0xff for i in range(16)])
    print("Formula test (a0 ^ text ^ 0xa5):", f_a5)

    # What if flag[i] = a0_in_c[i] ^ text[i] ^ ((i*13)&0xff)?
    f_13 = bytes([(a0_in_c[i] ^ text[i] ^ ((i*13)&0xff)) & 0xff for i in range(16)])
    print("Formula test (a0 ^ text ^ idx13):", f_13)

if __name__ == "__main__":
    main()
