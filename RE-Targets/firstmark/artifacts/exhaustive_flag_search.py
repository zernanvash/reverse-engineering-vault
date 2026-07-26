import os
import sys

# AES S-BOX for Approach D if needed
SBOX = [
    0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
    0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
    0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
    0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
    0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
    0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
    0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
    0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
    0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
    0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
    0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
    0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
    0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
    0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
    0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
    0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16
]

key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
text = [0x20,0x6b,0x65,0x65,0x70,0x20,0x79,0x6f, 0x75,0x72,0x20,0x73,0x74,0x65,0x65,0x6c] # " keep your steel"
a0_in_c = [0xb4,0xcf,0x4e,0xef,0xcb,0x76,0x4e,0xe1,0x80,0x06,0x29,0x15,0x44,0x6a,0xd3,0xfc]

candidates = set()

def is_valid_flag(b_array):
    if len(b_array) != 16:
        return False
    try:
        s = bytes(b_array).decode('ascii')
    except Exception:
        return False
    if not s.startswith("HTB{"):
        return False
    if not s.endswith("}"):
        return False
    for char in s:
        if ord(char) < 32 or ord(char) > 126:
            return False
    return True

def add_cand(b_array):
    if is_valid_flag(b_array):
        candidates.add(bytes(b_array).decode('ascii'))

# -------------------------------------------------------------
# APPROACH A: Direct table combinations
# -------------------------------------------------------------
tables = [key1, key2, key3, text, a0_in_c]
multipliers = [3, 7, 13, 17, 31]

for t1 in tables:
    for t2 in tables:
        for const in range(256):
            res1 = [(t1[i] ^ t2[i] ^ const) & 0xff for i in range(16)]
            add_cand(res1)
            res2 = [(t1[i] + t2[i] + const) & 0xff for i in range(16)]
            add_cand(res2)
            res3 = [(t1[i] - t2[i] - const) & 0xff for i in range(16)]
            add_cand(res3)
            res4 = [(t2[i] - t1[i] - const) & 0xff for i in range(16)]
            add_cand(res4)

for t1 in tables:
    for mult in multipliers:
        for const in range(256):
            res = [(t1[i] ^ ((i * mult) & 0xff) ^ const) & 0xff for i in range(16)]
            add_cand(res)
            res = [(t1[i] + ((i * mult) & 0xff) + const) & 0xff for i in range(16)]
            add_cand(res)
            res = [(t1[i] - ((i * mult) & 0xff) - const) & 0xff for i in range(16)]
            add_cand(res)

for t1 in tables:
    for t2 in tables:
        for mult in multipliers:
            res = [(t1[i] ^ t2[i] ^ ((i * mult) & 0xff)) & 0xff for i in range(16)]
            add_cand(res)
            res = [(t1[i] ^ text[i] ^ t2[i]) & 0xff for i in range(16)]
            add_cand(res)

# -------------------------------------------------------------
# APPROACH B: Cipher-based transforms
# -------------------------------------------------------------
for mult in multipliers:
    for c in range(256):
        res = [key3[i] ^ c ^ ((i * mult) & 0xff) for i in range(16)]
        add_cand(res)

for mult in multipliers:
    for c in [0x5a, 0xa5, 0x00]:
        res = []
        chain = 0
        for i in range(16):
            val = key3[i] ^ c ^ ((i * mult) & 0xff) ^ chain
            chain = val
            res.append(val & 0xff)
        add_cand(res)

for start_state in [0x5a, 0xa5, 0x00]:
    state = start_state
    res = []
    for i in range(16):
        val = key3[i] ^ state ^ key1[i] ^ key2[i]
        state = (state + key2[i]) & 0xff
        res.append(val & 0xff)
    add_cand(res)

# -------------------------------------------------------------
# APPROACH C: Sister challenge pattern
# -------------------------------------------------------------
for mult in multipliers:
    for start_state in [0x00, 0x5a, 0xa5, 0xff]:
        state = start_state
        res = []
        for i in range(16):
            state ^= key2[i]
            val = key3[i] ^ ((i * mult) & 0xff) ^ state
            res.append(val & 0xff)
        add_cand(res)
        
        state = start_state
        res = []
        for i in range(16):
            val = key3[i] ^ text[i] ^ state
            state ^= key1[i]
            res.append(val & 0xff)
        add_cand(res)
        
        state = start_state
        res = []
        for i in range(16):
            val = key3[i] ^ text[i] ^ state
            state = (state + key1[i]) & 0xff
            res.append(val & 0xff)
        add_cand(res)

res = [((key3[i] + key1[i]) & 0xff) ^ key2[i] for i in range(16)]
add_cand(res)

# -------------------------------------------------------------
# APPROACH D: Feistel / SPN / TEA patterns
# -------------------------------------------------------------
res_spn = [SBOX[(key3[i] ^ key2[i]) & 0xff] ^ key1[i] for i in range(16)]
add_cand(res_spn)

# -------------------------------------------------------------
# APPROACH E / F: Permutations & Hex Encoding
# -------------------------------------------------------------
hex_str = "".join([f"{x:02x}" for x in a0_in_c])
if "4854427b" in hex_str:
    idx = hex_str.find("4854427b")
    if idx + 32 <= len(hex_str):
        try:
            b_val = bytes.fromhex(hex_str[idx:idx+32])
            add_cand(list(b_val))
        except Exception:
            pass

out_path = "/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts/candidate_flags.txt"
with open(out_path, "w") as f:
    for c in sorted(list(candidates)):
        f.write(c + "\n")

print(f"Total candidate flags found: {len(candidates)}")
for c in candidates:
    print(f"[FOUND CANDIDATE FLAG]: {c}")
