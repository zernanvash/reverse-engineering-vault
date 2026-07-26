import sys

# 1. S-box & Inv S-box
inv27 = pow(27, -1, 256)
assert (27 * inv27) % 256 == 1

def sbox_byte(x):
    return ((x * 27) & 0xff) ^ 0x63

def inv_sbox_byte(y):
    return (((y ^ 0x63) * inv27) & 0xff)

SBOX = [sbox_byte(i) for i in range(256)]
INV_SBOX = [inv_sbox_byte(i) for i in range(256)]

# 2. PRNG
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

# 3. Permutation 2
# p2_out[i] = p2_in[P2_map[i]]
P2_map = [0, 5, 10, 15, 4, 9, 14, 3, 8, 13, 2, 7, 12, 1, 6, 11]

# Inverse P2: p2_in[P2_map[i]] = p2_out[i] => p2_in[j] = p2_out[INV_P2_map[j]]
INV_P2_map = [0] * 16
for i, src in enumerate(P2_map):
    INV_P2_map[src] = i

def rol8(val, count):
    count %= 8
    return ((val << count) | (val >> (8 - count))) & 0xff

def ror8(val, count):
    count %= 8
    return ((val >> count) | (val << (8 - count))) & 0xff

# 4. Rotor pass forward and inverse
def rotor_pass_forward(state, r):
    esi = r ^ 0xa5
    res = list(state)
    for k in range(16):
        count = (r + k) & 0x1f
        tmp = res[k] ^ (esi & 0xff)
        res[k] = rol8(tmp, count)
        esi = (esi + res[k]) & 0xffffffff
    return res

def rotor_pass_inverse(state, r):
    # To invert, we must process bytes in forward order because esi update depends on res[k] (the output byte!)
    # Notice: res[k] = rol8(tmp, count). Output byte AT position k IS res[k].
    # So during forward pass, state[k] (output) is produced, and esi is updated by adding res[k] (output)!
    # Therefore, knowing output state res, esi updates in EXACTLY THE SAME WAY as forward pass!
    esi = r ^ 0xa5
    orig_in = [0] * 16
    for k in range(16):
        count = (r + k) & 0x1f
        out_byte = state[k]
        # out_byte = rol8(in_byte ^ esi, count)
        # => in_byte ^ esi = ror8(out_byte, count)
        # => in_byte = ror8(out_byte, count) ^ esi
        orig_in[k] = ror8(out_byte, count) ^ (esi & 0xff)
        esi = (esi + out_byte) & 0xffffffff
    return orig_in

# Test rotor pass self-consistency
test_st = [i*17 % 256 for i in range(16)]
assert rotor_pass_inverse(rotor_pass_forward(test_st, 0), 0) == test_st
assert rotor_pass_inverse(rotor_pass_forward(test_st, 5), 5) == test_st

# 5. Full Forward Model
def forward_model(inp_bytes):
    # Initial input mask
    state = [inp_bytes[i] ^ input_mask[i] for i in range(16)]
    
    for r in range(10):
        # 1. XOR round key
        state = [state[i] ^ round_keys[r][i] for i in range(16)]
        
        # 2. SubBytes & P1 (P1 is identity)
        state = [SBOX[b] for b in state]
        
        # 3. Permutation 2
        state = [state[P2_map[i]] for i in range(16)]
        
        # 4. Rotor pass
        state = rotor_pass_forward(state, r)
        
    return state

# 6. Full Inverse Model
def inverse_model(target_state):
    state = list(target_state)
    
    for r in range(9, -1, -1):
        # 4. Undo Rotor pass
        state = rotor_pass_inverse(state, r)
        
        # 3. Undo Permutation 2
        # p2_out[i] = p2_in[P2_map[i]] -> so p2_in[j] = p2_out[INV_P2_map[j]]
        state = [state[INV_P2_map[j]] for j in range(16)]
        
        # 2. Undo SubBytes (P1 is identity)
        state = [INV_SBOX[b] for b in state]
        
        # 1. Undo XOR round key
        state = [state[i] ^ round_keys[r][i] for i in range(16)]
        
    # Undo initial input mask
    inp = [state[i] ^ input_mask[i] for i in range(16)]
    return bytes(inp)

# Target state at 0x402510
XOR_CONSTANT = bytes.fromhex("7ac4119e386df0528b2fd74019a663ec")

# Solve flag
recovered_flag_bytes = inverse_model(XOR_CONSTANT)
print("Recovered flag bytes:", recovered_flag_bytes)

try:
    flag_str = recovered_flag_bytes.decode('ascii')
    print("Flag string:", flag_str)
except Exception as e:
    print("Not valid ASCII:", e)

# Verification 1: Forward model self-consistency
test_flag = b"HTB{test_flag123}"
assert bytes(forward_model(inverse_model(XOR_CONSTANT))) == XOR_CONSTANT
print("Verification 1 passed: forward_model(inverse_model(XOR_CONSTANT)) == XOR_CONSTANT!")

