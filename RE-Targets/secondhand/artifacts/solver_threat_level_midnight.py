import struct, sys

SB = [(i * 27) & 0xff ^ 0x63 for i in range(256)]
ISB = [0] * 256
for i, v in enumerate(SB): ISB[v] = i

def prng_bytes():
    x = 0x9e3779b97f4a7c15
    out = []
    for _ in range(176):
        t = x ^ (x >> 30)
        t = (t * 0x100000001b3) & 0xffffffffffffffff
        b = (t ^ (t >> 27)) & 0xff
        out.append(b)
        x = t ^ (t >> 27)
    return bytes(out)

PRNB = prng_bytes()
MASK = list(PRNB[:16])
RK = [list(PRNB[16+r*16:32+r*16]) for r in range(10)]
TGT = bytes.fromhex('7ac4119e386df0528b2fd74019a663ec')

def rol(x, n): n &= 7; return ((x << n) | (x >> (8 - n))) & 0xff
def ror(x, n): n &= 7; return ((x >> n) | (x << (8 - n))) & 0xff

def rotor_pass(s, rnd):
    s = list(s)
    esi = rnd ^ 0xa5
    for k in range(16):
        cnt = (rnd + k) & 0x1f
        tmp = s[k] ^ (esi & 0xff)
        s[k] = rol(tmp, cnt)
        esi = (esi + s[k]) & 0xffffffff
    return s

def inv_rotor_pass(s, rnd):
    s = list(s)
    esi_v = []
    esi = rnd ^ 0xa5
    for k in range(16):
        esi_v.append(esi & 0xff)
        esi = (esi + s[k]) & 0xffffffff
    for k in range(15, -1, -1):
        cnt = (rnd + k) & 0x1f
        s[k] = ror(s[k], cnt) ^ esi_v[k]
    return s

# ShiftRows permutation (from Perm2 trace)
SR = [0, 5, 10, 15, 4, 9, 14, 3, 8, 13, 2, 7, 12, 1, 6, 11]
ISR = [0] * 16
for d, s in enumerate(SR): ISR[s] = d

def fwd_round(s, rk, rnd):
    for i in range(16): s[i] ^= rk[i]
    s = [SB[b] for b in s]
    s = [s[src] for src in SR]
    s = rotor_pass(s, rnd)
    return s

def inv_round(s, rk, rnd):
    s = inv_rotor_pass(s, rnd)
    s = [s[src] for src in ISR]
    s = [ISB[b] for b in s]
    for i in range(16): s[i] ^= rk[i]
    return s

def fwd(inp):
    s = list(inp)
    for i in range(16): s[i] ^= MASK[i]
    for r in range(10): s = fwd_round(s, RK[r], r)
    return s

def inv(state):
    s = list(state)
    for r in range(9, -1, -1): s = inv_round(s, RK[r], r)
    for i in range(16): s[i] ^= MASK[i]
    return s

# Verify consistency
test = [(i * 37 + 13) & 0xff for i in range(16)]
assert inv(fwd(test)) == test, "roundtrip fail"

# Solve
sol = inv(TGT)
print(f"Solution: {bytes(sol).hex()}")
print(f"Printable: {all(32 <= c < 127 for c in sol)}")
try:
    print(f"Flag: {bytes(sol).decode('ascii')}")
except:
    pass

# Verify
verify = fwd(sol)
print(f"Verify: {bytes(verify).hex()}")
print(f"Match:  {bytes(verify) == TGT}")
