#!/usr/bin/env python3
"""
Solver for redline (ThryveCTF)
Extracts the 2,972-gate dual-rail circuit and 320 output checks from redline,
converts the circuit to Algebraic Normal Form (ANF) polynomials over GF(2),
builds a combined system of linear and quadratic constraints, and solves
using parity-accelerated linear elimination.
"""

import struct
import sys
import os

def solve():
    bin_path = '/home/kaizo/thryvectf/rev/redline/redline'
    if not os.path.exists(bin_path):
        bin_path = 'redline'
        
    with open(bin_path, 'rb') as f:
        data = f.read()

    def vaddr_to_off(vaddr):
        return vaddr - 0x400000

    table_off = vaddr_to_off(0x4a14a0)
    table_end_off = vaddr_to_off(0x4ace60)
    num_gates = (table_end_off - table_off) // 16

    def poly_add(p1, c1, p2, c2):
        return p1 ^ p2, c1 ^ c2

    def poly_not(p, c):
        return p, c ^ 1

    def poly_nand(p1, c1, p2, c2):
        terms = set()
        c = (c1 * c2) ^ 1
        if c1: terms ^= p2
        if c2: terms ^= p1
        for t1 in p1:
            for t2 in p2:
                combined = tuple(sorted(set(t1 + t2)))
                if combined in terms: terms.remove(combined)
                else: terms.add(combined)
        return terms, c

    wires_p = {i: {(i,)} for i in range(288)}
    wires_c = {i: 0 for i in range(288)}

    for g_idx in range(num_gates):
        off = table_off + g_idx * 16
        fn_ptr, in1, in2, out, pad = struct.unpack_from('<QHHHH', data, off)
        if fn_ptr == 0x401bb0:
            p, c = poly_not(wires_p[in1], wires_c[in1])
            wires_p[in2], wires_c[in2] = p, c
        elif fn_ptr == 0x401bd0:
            p, c = poly_add(wires_p[in1], wires_c[in1], wires_p[in2], wires_c[in2])
            wires_p[out], wires_c[out] = p, c
        elif fn_ptr == 0x401c00:
            p, c = poly_nand(wires_p[in1], wires_c[in1], wires_p[in2], wires_c[in2])
            wires_p[out], wires_c[out] = p, c
        elif fn_ptr == 0x401c30:
            wires_p[in2], wires_c[in2] = set(wires_p[in1]), wires_c[in1]
            wires_p[out], wires_c[out] = set(wires_p[in1]), wires_c[in1]

    out_indices_off = vaddr_to_off(0x47ec00)
    expected_bits_off = vaddr_to_off(0x47ef20)

    and_map = {}
    and_list = []
    for i in range(320):
        wire_idx = struct.unpack_from('<H', data, out_indices_off + i*2)[0]
        p = wires_p[wire_idx]
        for t in p:
            if len(t) == 2 and t not in and_map:
                and_map[t] = len(and_list)
                and_list.append(t)

    initial_rows = []
    for i in range(320):
        wire_idx = struct.unpack_from('<H', data, out_indices_off + i*2)[0]
        expected_byte = data[expected_bits_off + (i >> 3)]
        expected_bit = (expected_byte >> (i & 7)) & 1
        p = wires_p[wire_idx]
        c = wires_c[wire_idx]
        
        mask = 0
        for t in p:
            if len(t) == 1: mask |= (1 << t[0])
            elif len(t) == 2: mask |= (1 << (288 + and_map[t]))
        initial_rows.append((mask, expected_bit ^ c))

    # Bit 7 = 0 for all 36 bytes (printable ASCII)
    for b in range(36):
        initial_rows.append((1 << (b * 8 + 7), 0))

    # Flag format constraints: ThryveCTF{...}
    prefix = b'ThryveCTF{'
    suffix = b'}'
    for b_idx, byte_val in enumerate(prefix):
        for bit in range(8):
            initial_rows.append((1 << (b_idx * 8 + bit), (byte_val >> bit) & 1))
    for bit in range(8):
        initial_rows.append((1 << (35 * 8 + bit), (ord('}') >> bit) & 1))

    num_vars = 288 + len(and_list)

    A = [m for m, r in initial_rows]
    B = [r for m, r in initial_rows]
    rank = 0
    pivot_cols = []
    for col in range(num_vars):
        p = None
        for r in range(rank, len(A)):
            if (A[r] >> col) & 1: p = r; break
        if p is not None:
            A[rank], A[p] = A[p], A[rank]
            B[rank], B[p] = B[p], B[rank]
            for r in range(len(A)):
                if r != rank and ((A[r] >> col) & 1):
                    A[r] ^= A[rank]
                    B[r] ^= B[rank]
            pivot_cols.append(col)
            rank += 1

    free_cols = [c for c in range(num_vars) if c not in pivot_cols]
    num_free = len(free_cols)

    var_mask = [0] * num_vars
    var_const = [0] * num_vars

    for j in range(num_free):
        var_mask[free_cols[j]] = (1 << j)
        var_const[free_cols[j]] = 0

    for r in range(rank):
        c = pivot_cols[r]
        mask = 0
        for j in range(num_free):
            if (A[r] >> free_cols[j]) & 1:
                mask |= (1 << j)
        var_mask[c] = mask
        var_const[c] = B[r]

    total_states = 1 << num_free
    for state in range(total_states):
        ok = True
        for w_idx, (u, v) in enumerate(and_list):
            w_var = 288 + w_idx
            u_val = var_const[u] ^ ((state & var_mask[u]).bit_count() & 1)
            v_val = var_const[v] ^ ((state & var_mask[v]).bit_count() & 1)
            w_val = var_const[w_var] ^ ((state & var_mask[w_var]).bit_count() & 1)
            if w_val != (u_val & v_val):
                ok = False
                break
        if ok:
            ans = bytearray()
            for b in range(36):
                ch = 0
                for bit in range(8):
                    var = b * 8 + bit
                    bit_val = var_const[var] ^ ((state & var_mask[var]).bit_count() & 1)
                    ch |= (bit_val << bit)
                ans.append(ch)
            return bytes(ans)

    return None

if __name__ == '__main__':
    flag = solve()
    print('Flag:', flag.decode() if flag else 'Not found')
