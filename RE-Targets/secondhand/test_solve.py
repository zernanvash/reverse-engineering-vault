import sys

# Compute inverse of 27 mod 256
inv27 = pow(27, -1, 256) # should be 19 (0x13)
assert (27 * inv27) % 256 == 1

def sbox_byte(x):
    return ((x * 27) & 0xff) ^ 0x63

def inv_sbox_byte(y):
    return (((y ^ 0x63) * inv27) & 0xff)

SBOX = [sbox_byte(i) for i in range(256)]
INV_SBOX = [inv_sbox_byte(i) for i in range(256)]
for i in range(256):
    assert INV_SBOX[SBOX[i]] == i

print("SBOX checks out!")

# PRNG implementation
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

print("Input mask:", input_mask)
print("Round keys 0:", round_keys[0])

