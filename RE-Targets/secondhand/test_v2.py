import sys
from solve_all_decisions import prng_bytes, solve, rotor_A_inv

def prng_v2(seed):
    bytes_out = []
    curr = seed
    for _ in range(176):
        x1 = curr ^ (curr >> 30)
        x2 = (x1 * 0x100000001b3) & 0xffffffffffffffff
        v = (x2 ^ (x2 >> 27)) & 0xffffffffffffffff
        bytes_out.append(v & 0xff)
        curr = x2
    return bytes_out

prng_b2 = prng_v2(0x9e3779b97f4a7c15)
input_mask_v2 = prng_b2[:16]
round_keys_v2 = [prng_b2[16 + i*16 : 16 + (i+1)*16] for i in range(10)]

inv27 = pow(27, -1, 256)
def sbox_byte(x): return ((x * 27) & 0xff) ^ 0x63
def inv_sbox_byte(y): return (((y ^ 0x63) * inv27) & 0xff)
SBOX = [sbox_byte(i) for i in range(256)]
INV_SBOX = [inv_sbox_byte(i) for i in range(256)]

P2_map = [0, 5, 10, 15, 4, 9, 14, 3, 8, 13, 2, 7, 12, 1, 6, 11]
INV_P2_map = [0] * 16
for i, src in enumerate(P2_map): INV_P2_map[src] = i

target = bytes.fromhex("7ac4119e386df0528b2fd74019a663ec")
state = list(target)
for r in range(9, -1, -1):
    state = rotor_A_inv(state, r)
    state = [state[INV_P2_map[j]] for j in range(16)]
    state = [INV_SBOX[b] for b in state]
    state = [state[i] ^ round_keys_v2[r][i] for i in range(16)]

state = [state[i] ^ input_mask_v2[i] for i in range(16)]
print("PRNG V2 solved input:", bytes(state))
