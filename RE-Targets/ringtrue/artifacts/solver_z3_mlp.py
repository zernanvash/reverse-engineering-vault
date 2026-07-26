#!/usr/bin/env python3
"""
Z3 solver for ringtrue MLP challenge.
Finds 8 int32 tones that produce ECHO_S output through the 3-layer MLP.
"""
import struct, hashlib
from pwn import *
from z3 import *

e = ELF('/home/kaizo/challenges/rev/cyber-apocalypse-ctf/ringtrue/ringtrue')

def read_weights(addr):
    return list(struct.unpack('<' + 'b' * 64, e.read(addr, 64)))

def read_biases(addr):
    return list(struct.unpack('<' + 'i' * 8, e.read(addr, 32)))

L0_W = read_weights(0x5180)
L1_W = read_weights(0x5140)
L2_W = read_weights(0x5100)
L0_B = read_biases(0x50e0)
L1_B = read_biases(0x50c0)
L2_B = read_biases(0x50a0)
echo_data = e.read(0x5060, 64)
ECHO_S = list(struct.unpack('<' + 'q' * 8, echo_data))

solver = Solver()
x = [Int(f'x{i}') for i in range(8)]

def dense(vars_64, weights, biases):
    outs = []
    for n in range(8):
        acc = biases[n]
        for j in range(8):
            acc += weights[n * 8 + j] * vars_64[j]
        outs.append(acc)
    return outs

def leaky_relu(vars_64):
    return [If(v >= 0, v, 2 * v) for v in vars_64]

l0 = leaky_relu(dense(x, L0_W, L0_B))
l1 = leaky_relu(dense(l0, L1_W, L1_B))
l2 = dense(l1, L2_W, L2_B)

for i in range(8):
    solver.add(l2[i] == ECHO_S[i])
for i in range(8):
    solver.add(x[i] >= -(2**31))
    solver.add(x[i] <= 2**31 - 1)

assert solver.check() == sat
m = solver.model()
inputs = [m[xi].as_long() for xi in x]
print(f"Inputs: {inputs}")

input_bytes = b''.join(struct.pack('<i', v) for v in inputs)
h = hashlib.sha256(input_bytes).digest()
vow = e.read(0x5030, 30)
flag = bytes([h[i] ^ vow[i] for i in range(30)])
print(f"Flag: {flag.decode()}")
