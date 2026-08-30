#!/usr/bin/env python3
"""
pekaboo Solver
Reverses custom bytecode VM validation in pekaboo using GF(2) Gaussian elimination.
"""

import struct
import subprocess
import sys

def u64(x):
    return x & 0xffffffffffffffff

def rol64(x, n):
    return u64((x << n) | (x >> (64 - n)))

def ror64(x, n):
    return u64((x >> n) | (x << (64 - n)))

def mix64(x):
    x = u64(x)
    x = u64((x ^ (x >> 30)) * 0xbf58476d1ce4e5b9)
    x = u64((x ^ (x >> 27)) * 0x94d049bb133111eb)
    x = u64(x ^ (x >> 31))
    return x

def solve_pekaboo(binary_path="/home/kaizo/thryvectf/rev/black_blood/pekaboo/pekaboo"):
    with open(binary_path, "rb") as f:
        data = f.read()

    DAT_63c0 = [struct.unpack_from("<Q", data, 0x63c0 + i*8)[0] for i in range(13)]
    DAT_6340 = [struct.unpack_from("<Q", data, 0x6340 + i*8)[0] for i in range(13)]
    DAT_6300 = [struct.unpack_from("<I", data, 0x6300 + i*4)[0] for i in range(13)]
    DAT_62d0 = [struct.unpack_from("<H", data, 0x62d0 + i*2)[0] for i in range(13)]
    DAT_14018 = struct.unpack_from("<Q", data, 0x14018)[0]
    DAT_14010 = struct.unpack_from("<Q", data, 0x14010)[0]

    # Pre-main initialization functions (_INIT_0, _INIT_1, _INIT_2)
    DAT_14018 = u64(rol64(DAT_14018 ^ 0xf071dd5262dca406, 0x11) + 0x2bdf4d1ae947bb7c)
    u1 = mix64(DAT_14018)
    DAT_14010 = u64(DAT_14010 ^ u1)

    DAT_14018 = u64(rol64(DAT_14018 + 0xa450ffb79267f445, 0x1d) ^ 0xcda2cc6ad9b3512a)
    DAT_14010 = u64(rol64(DAT_14018, 7) + DAT_14010)

    u1 = mix64(DAT_14018 ^ 0x339d7d9bd931bad2)
    DAT_14018 = u64(u1 + 0x8ab94c26a88c6e2b)
    DAT_14010 = u64(ror64(DAT_14018, 0x17) ^ DAT_14010)

    def extract_round_equations(round_idx, param_4):
        param_5 = 0
        u13 = DAT_63c0[round_idx]
        u11 = param_5 ^ DAT_14018 ^ param_4 ^ u13 ^ u64((round_idx + 1) * 0xa0761d6478bd642f)
        u12 = mix64(u11)

        u11_orig = DAT_6340[round_idx]
        u15 = mix64(u11_orig ^ u12 ^ 0xe7037ed1a0b428db)

        u4 = DAT_6300[round_idx]
        num_insns = DAT_62d0[round_idx]

        pc = 0
        local_d8 = 0
        local_e0 = 0
        equations = []

        cycle = 0
        while pc < num_insns and cycle < 10001:
            cycle += 1
            raw_insn = struct.unpack_from("<Q", data, 0x6810 + (u4 + pc)*8)[0]
            u2 = pc + 1
            k = mix64(u64(u2 * 0x8ebc6af09c88c6e3) ^ u12 ^ 0x589965cc75374cc3)
            u20 = raw_insn ^ k

            opcode = u20 & 0xff
            if opcode == 0x07:
                lVar1 = ((u20 >> 8) & 0xff) + 1
                local_d8 = mix64(u64(lVar1 * 0x9e3779b97f4a7c15) ^ u11_orig ^ 0x243f6a8885a308d3)
                local_e0 = mix64(u64(lVar1 * 0xd1b54a32d192ed03) ^ u11_orig ^ 0x13198a2e03707344) & 0xffffffffff
                pc += 1
            elif opcode == 0x19:
                cur_mask = (local_e0 << 64) | local_d8
                pc += 1
            elif opcode == 0x6e:
                imm8 = (u20 >> 8) & 0xff
                target_idx = imm8 >> 3
                bit_idx = imm8 & 7
                mix = mix64(u64((target_idx + 1) * 0xa0761d6478bd642f) ^ u15 ^ 0xe7037ed1a0b428db)
                target_byte = data[0x6760 + target_idx + round_idx * 13]
                expected_bit = ((mix ^ target_byte) >> bit_idx) & 1
                equations.append((cur_mask, expected_bit))
                pc += 1
            elif opcode in (0x33, 0x01, 0x29, 0x40, 0xc4):
                pc += 1
            elif opcode == 0x55:
                break
            elif opcode == 0xdf:
                rel_jmp = struct.unpack("<h", struct.pack("<H", (u20 >> 16) & 0xffff))[0]
                pc += rel_jmp
            else:
                pc += 1

        return equations, u11_orig, u12, u13

    local_688 = 0x5075fcdbf977489a
    local_678 = 0x9e3779b97f4a7c15
    inputs = []

    for round_idx in range(13):
        eqs, u11_orig, u12, u13 = extract_round_equations(round_idx, local_688)
        A = []
        b = []
        for mask, expected in eqs:
            row = [(mask >> i) & 1 for i in range(104)]
            A.append(row)
            b.append(expected)

        n = 104
        for col in range(n):
            pivot = None
            for r in range(col, len(A)):
                if A[r][col] == 1:
                    pivot = r
                    break
            if pivot is None:
                raise ValueError(f"Singular system in round {round_idx}")
            A[col], A[pivot] = A[pivot], A[col]
            b[col], b[pivot] = b[pivot], b[col]

            for r in range(len(A)):
                if r != col and A[r][col] == 1:
                    for c in range(col, n):
                        A[r][c] ^= A[col][c]
                    b[r] ^= b[col]

        val_104 = 0
        for i in range(104):
            if b[i]:
                val_104 |= (1 << i)

        ans_bytes = val_104.to_bytes(13, "little")
        inputs.append(ans_bytes)

        # Chaining state update
        u_in_0_7 = struct.unpack("<Q", ans_bytes[:8])[0]
        u_in_8_12 = int.from_bytes(ans_bytes[8:13], "little")
        uVar14 = u64((u_in_8_12 << 17) ^ u_in_0_7 ^ 0x6a09e667f3bcc909)
        uVar14 = mix64(uVar14)
        local_610 = mix64(u11_orig ^ u12 ^ uVar14 ^ u13)

        u14_dat = DAT_63c0[round_idx]
        local_688 = mix64(local_688 ^ local_610 ^ u14_dat ^ local_678)
        local_678 = u64(local_678 + 0x9e3779b97f4a7c15)

    return inputs

if __name__ == "__main__":
    inputs = solve_pekaboo()
    payload = b"".join(s + b"\n" for s in inputs)
    res = subprocess.run(
        ["/home/kaizo/thryvectf/rev/black_blood/pekaboo/pekaboo"],
        input=payload,
        capture_output=True
    )
    output = res.stdout.decode(errors="replace")
    print(output)
