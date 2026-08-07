#!/usr/bin/env python3
"""Hashword's SHA-256 variant and iterative answer verifier.

Only deviation from SHA-256 is big Sigma1:
  ROTR6(e) ^ ROTR11(e) ^ ROTR26(e)
instead of ROTR6 ^ ROTR11 ^ ROTR25.
"""
import struct

IV = (0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
      0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19)
K = (
0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2)
MASK = 0xffffffff

def ror(x, n):
    return ((x >> n) | (x << (32 - n))) & MASK

def digest(data: bytes) -> bytes:
    bitlen = len(data) * 8
    msg = data + b'\x80'
    msg += b'\0' * ((55 - len(data)) % 64)
    msg += struct.pack('>Q', bitlen)
    h = list(IV)
    for off in range(0, len(msg), 64):
        w = list(struct.unpack('>16I', msg[off:off+64])) + [0] * 48
        for i in range(16, 64):
            s0 = ror(w[i-15],7) ^ ror(w[i-15],18) ^ (w[i-15] >> 3)
            s1 = ror(w[i-2],17) ^ ror(w[i-2],19) ^ (w[i-2] >> 10)
            w[i] = (w[i-16] + s0 + w[i-7] + s1) & MASK
        a,b,c,d,e,f,g,hh = h
        for i in range(64):
            S1 = ror(e,6) ^ ror(e,11) ^ ror(e,26)  # challenge mutation
            ch = (e & f) ^ ((~e) & g)
            t1 = (hh + S1 + ch + K[i] + w[i]) & MASK
            S0 = ror(a,2) ^ ror(a,13) ^ ror(a,22)
            maj = (a & b) ^ (a & c) ^ (b & c)
            t2 = (S0 + maj) & MASK
            hh,g,f,e,d,c,b,a = g,f,e,(d+t1)&MASK,c,b,a,(t1+t2)&MASK
        h = [(x+y)&MASK for x,y in zip(h,(a,b,c,d,e,f,g,hh))]
    return struct.pack('>8I', *h)

def answer_digest(number: int, direction: str, answer: str) -> bytes:
    x = answer.encode()
    prefix = f'{number}{direction}:'.encode()
    for i in range(100000 + number):
        x = digest(prefix + str(i).encode() + x)
    return x

if __name__ == '__main__':
    import sys
    n, direction, answer = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    print(answer_digest(n, direction, answer).hex())
