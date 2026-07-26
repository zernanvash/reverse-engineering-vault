"""Solve secondhand JIT challenge: find 8-byte input producing flag HTB{...}"""
import struct, hashlib

# Constants
MASK = 0xa5a5a5a5deadbeef
MUL = 0x100000001b3
TARGET = 0xb8491337c0debabe
MOD = 2**64

def ror64(x, n):
    n &= 63
    return ((x >> n) | (x << (64 - n))) & (MOD - 1)

def rol64(x, n):
    n &= 63
    return ((x << n) | (x >> (64 - n))) & (MOD - 1)

# Invert JIT: ~rol(x ^ MASK, 17) * MUL = TARGET
# x = ror((~TARGET) * inv(MUL), 17) ^ MASK
inv_mul = pow(MUL, -1, MOD)
not_target = TARGET ^ (MOD - 1)
rol_val = (not_target * inv_mul) & (MOD - 1)
x = ror64(rol_val, 17) ^ MASK

print(f'Seed: {x:#018x}')
print(f'Input bytes: {x.to_bytes(8, "little").hex()}')

# Verify JIT
jit = (~(rol64(x ^ MASK, 17) * MUL)) & (MOD - 1)
assert jit == TARGET, f'JIT mismatch: {jit:#x} != {TARGET:#x}'
print('JIT verification: OK')

# Generate flag via SplitMix64
delta = 0x9e3779b97f4a7c15
r9 = 0xbf58476d1ce4e5b9
r8 = 0x94d049bb133111eb
ct = bytes.fromhex('55dd4eb0a2b16c88e3a2d4224a1b250eb720db0bfa')

z = x
prng = []
for _ in range(3):
    z = (z + delta) & (MOD - 1)
    t = z
    t ^= (t >> 30) & (MOD - 1)
    t = (t * r9) & (MOD - 1)
    t ^= (t >> 27) & (MOD - 1)
    t = (t * r8) & (MOD - 1)
    t ^= (t >> 31) & (MOD - 1)
    prng.extend((t >> (8 * i)) & 0xff for i in range(8))

flag = bytes(ct[i] ^ prng[i] for i in range(21))
print(f'Flag: {flag.decode()}')

# Write flag
with open('flag.txt', 'w') as f:
    f.write(flag.decode())
print('Written to flag.txt')
