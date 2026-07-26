import sys

# S-box & Inv S-box
inv27 = pow(27, -1, 256)
def sbox_byte(x): return ((x * 27) & 0xff) ^ 0x63
def inv_sbox_byte(y): return (((y ^ 0x63) * inv27) & 0xff)
SBOX = [sbox_byte(i) for i in range(256)]
INV_SBOX = [inv_sbox_byte(i) for i in range(256)]

# PRNG
seed = 0x9e3779b97f4a7c15
prng_bytes = []
curr = seed
for _ in range(176):
    x1 = curr ^ (curr >> 30)
    x2 = (x1 * 0x100000001b3) & 0xffffffffffffffff
    val = (x2 ^ (x2 >> 27)) & 0xff
    prng_bytes.append(val)
    curr = (x2 ^ (x2 >> 27)) & 0xffffffffffffffff

input_mask = prng_bytes[:16]
round_keys = [prng_bytes[16 + i*16 : 16 + (i+1)*16] for i in range(10)]

P2_map = [0, 5, 10, 15, 4, 9, 14, 3, 8, 13, 2, 7, 12, 1, 6, 11]
INV_P2_map = [0] * 16
for i, src in enumerate(P2_map): INV_P2_map[src] = i

def rol8(val, count):
    count %= 8
    return ((val << count) | (val >> (8 - count))) & 0xff

def ror8(val, count):
    count %= 8
    return ((val >> count) | (val << (8 - count))) & 0xff

# Let's test both rotor variants!
# Variant A: esi += out_byte (what's in disasm: add esi, edx where edx was stored byte)
# Variant B: esi += in_byte (if edx was edx before rol)

def rotor_A_inv(state, r):
    esi = r ^ 0xa5
    orig_in = [0] * 16
    for k in range(16):
        count = (r + k) & 0x1f
        out_b = state[k]
        orig_in[k] = ror8(out_b, count) ^ (esi & 0xff)
        esi = (esi + out_b) & 0xffffffff
    return orig_in

def rotor_B_inv(state, r):
    esi = r ^ 0xa5
    orig_in = [0] * 16
    for k in range(16):
        count = (r + k) & 0x1f
        out_b = state[k]
        in_b = ror8(out_b, count) ^ (esi & 0xff)
        orig_in[k] = in_b
        esi = (esi + (in_b ^ (esi & 0xff))) & 0xffffffff
    return orig_in

def solve(has_input_mask, rotor_inv_func):
    target = bytes.fromhex("7ac4119e386df0528b2fd74019a663ec")
    state = list(target)
    for r in range(9, -1, -1):
        state = rotor_inv_func(state, r)
        state = [state[INV_P2_map[j]] for j in range(16)]
        state = [INV_SBOX[b] for b in state]
        state = [state[i] ^ round_keys[r][i] for i in range(16)]
    if has_input_mask:
        state = [state[i] ^ input_mask[i] for i in range(16)]
    return bytes(state)

XOR_CONST = bytes.fromhex("7ac4119e386df0528b2fd74019a663ec")

print("1. With input mask, Rotor A:", solve(True, rotor_A_inv))
print("2. No input mask,   Rotor A:", solve(False, rotor_A_inv))
print("3. With input mask, Rotor B:", solve(True, rotor_B_inv))
print("4. No input mask,   Rotor B:", solve(False, rotor_B_inv))

print("All variants printed.")
