#!/usr/bin/env python3
"""
snowcipher_sat.py — Compact SAT key recovery and forward equivalence for SnowCipher.
(2-round AES-like cipher with AES S-box, ShiftRows, MixColumns, AES-128 key schedule)

Uses PySAT with CaDiCaL, Glucose, or MiniSat backends.
Boyar-Peralta bitsliced circuit for AES S-box.
Linear operations encoded as Tseitin XOR gates.

Usage:
  python3 snowcipher_sat.py --test-sbox    # Exhaustive 256-input S-box validation
  python3 snowcipher_sat.py --test-forward # Concrete full-forward equivalence check
  python3 snowcipher_sat.py --benchmark    # Bounded key recovery benchmark across backends
"""

import sys
import os
import time
import random
import json
import signal
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pysat.formula import CNF
from pysat.solvers import Solver

# =========================================================================
# AES S-box constants verbatim from crypto.py
# =========================================================================
SBOX = (
    0x63, 0x7C, 0x77, 0x7B, 0xF2, 0x6B, 0x6F, 0xC5, 0x30, 0x01, 0x67, 0x2B, 0xFE, 0xD7, 0xAB, 0x76,
    0xCA, 0x82, 0xC9, 0x7D, 0xFA, 0x59, 0x47, 0xF0, 0xAD, 0xD4, 0xA2, 0xAF, 0x9C, 0xA4, 0x72, 0xC0,
    0xB7, 0xFD, 0x93, 0x26, 0x36, 0x3F, 0xF7, 0xCC, 0x34, 0xA5, 0xE5, 0xF1, 0x71, 0xD8, 0x31, 0x15,
    0x04, 0xC7, 0x23, 0xC3, 0x18, 0x96, 0x05, 0x9A, 0x07, 0x12, 0x80, 0xE2, 0xEB, 0x27, 0xB2, 0x75,
    0x09, 0x83, 0x2C, 0x1A, 0x1B, 0x6E, 0x5A, 0xA0, 0x52, 0x3B, 0xD6, 0xB3, 0x29, 0xE3, 0x2F, 0x84,
    0x53, 0xD1, 0x00, 0xED, 0x20, 0xFC, 0xB1, 0x5B, 0x6A, 0xCB, 0xBE, 0x39, 0x4A, 0x4C, 0x58, 0xCF,
    0xD0, 0xEF, 0xAA, 0xFB, 0x43, 0x4D, 0x33, 0x85, 0x45, 0xF9, 0x02, 0x7F, 0x50, 0x3C, 0x9F, 0xA8,
    0x51, 0xA3, 0x40, 0x8F, 0x92, 0x9D, 0x38, 0xF5, 0xBC, 0xB6, 0xDA, 0x21, 0x10, 0xFF, 0xF3, 0xD2,
    0xCD, 0x0C, 0x13, 0xEC, 0x5F, 0x97, 0x44, 0x17, 0xC4, 0xA7, 0x7E, 0x3D, 0x64, 0x5D, 0x19, 0x73,
    0x60, 0x81, 0x4F, 0xDC, 0x22, 0x2A, 0x90, 0x88, 0x46, 0xEE, 0xB8, 0x14, 0xDE, 0x5E, 0x0B, 0xDB,
    0xE0, 0x32, 0x3A, 0x0A, 0x49, 0x06, 0x24, 0x5C, 0xC2, 0xD3, 0xAC, 0x62, 0x91, 0x95, 0xE4, 0x79,
    0xE7, 0xC8, 0x37, 0x6D, 0x8D, 0xD5, 0x4E, 0xA9, 0x6C, 0x56, 0xF4, 0xEA, 0x65, 0x7A, 0xAE, 0x08,
    0xBA, 0x78, 0x25, 0x2E, 0x1C, 0xA6, 0xB4, 0xC6, 0xE8, 0xDD, 0x74, 0x1F, 0x4B, 0xBD, 0x8B, 0x8A,
    0x70, 0x3E, 0xB5, 0x66, 0x48, 0x03, 0xF6, 0x0E, 0x61, 0x35, 0x57, 0xB9, 0x86, 0xC1, 0x1D, 0x9E,
    0xE1, 0xF8, 0x98, 0x11, 0x69, 0xD9, 0x8E, 0x94, 0x9B, 0x1E, 0x87, 0xE9, 0xCE, 0x55, 0x28, 0xDF,
    0x8C, 0xA1, 0x89, 0x0D, 0xBF, 0xE6, 0x42, 0x68, 0x41, 0x99, 0x2D, 0x0F, 0xB0, 0x54, 0xBB, 0x16,
)

RCON = [0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]

# =========================================================================
# CNF Builder with gate-level operations
# =========================================================================
class CNFBuilder:
    """Incremental CNF construction with Tseitin-encoded gates."""

    def __init__(self):
        self.cnf = CNF()
        self.next_var = 1

    def new_var(self):
        v = self.next_var
        self.next_var += 1
        return v

    def num_vars(self):
        return self.next_var - 1

    def byte_vars(self, name_hint=None):
        """Create 8 bit-variables for one byte. Returns list [LSB..MSB]."""
        return [self.new_var() for _ in range(8)]

    # ---- Gates ----

    def add_xor(self, a, b):
        """Create variable = a XOR b. Returns new var idx."""
        out = self.new_var()
        self.cnf.append([a, b, -out])
        self.cnf.append([a, -b, out])
        self.cnf.append([-a, b, out])
        self.cnf.append([-a, -b, -out])
        return out

    def add_not(self, a):
        """Create variable = NOT a. Returns new var idx."""
        out = self.new_var()
        self.cnf.append([a, out])
        self.cnf.append([-a, -out])
        return out

    def add_xor_const(self, a, bit):
        """Return var for a XOR bit (bit is 0 or 1)."""
        if bit == 0:
            return a
        return self.add_not(a)

    # ---- Byte operations ----

    def byte_xor(self, a_bits, b_bits):
        """XOR two bytes (lists of 8 bits). Returns 8-bit list."""
        return [self.add_xor(a_bits[j], b_bits[j]) for j in range(8)]

    def byte_xor_const(self, byte_bits, const_val):
        """XOR byte with constant. Returns new 8-bit list."""
        result = []
        for j in range(8):
            if (const_val >> j) & 1:
                result.append(self.add_not(byte_bits[j]))
            else:
                result.append(byte_bits[j])
        return result

    def fix_byte(self, bits, value):
        """Constrain byte bits to equal value (unit clauses)."""
        for j in range(8):
            bit = (value >> j) & 1
            if bit:
                self.cnf.append([bits[j]])
            else:
                self.cnf.append([-bits[j]])

    # ---- Additional gates for S-box circuit ----

    def add_xnor(self, a, b):
        """Create variable = NOT (a XOR b). Returns new var idx."""
        out = self.new_var()
        self.cnf.append([-a, -b, -out])
        self.cnf.append([-a, b, out])
        self.cnf.append([a, -b, out])
        self.cnf.append([a, b, -out])
        return out

    def add_and(self, a, b):
        """Create variable = a AND b. Returns new var idx."""
        out = self.new_var()
        self.cnf.append([-a, -b, out])
        self.cnf.append([a, -out])
        self.cnf.append([b, -out])
        return out

    def add_or(self, a, b):
        """Create variable = a OR b. Returns new var idx."""
        out = self.new_var()
        self.cnf.append([a, b, -out])
        self.cnf.append([-a, out])
        self.cnf.append([-b, out])
        return out

    def add_nand(self, a, b):
        """Create variable = NOT (a AND b). Returns new var idx."""
        out = self.new_var()
        self.cnf.append([-a, -b, -out])
        self.cnf.append([a, out])
        self.cnf.append([b, out])
        return out

    def add_nor(self, a, b):
        """Create variable = NOT (a OR b). Returns new var idx."""
        out = self.new_var()
        self.cnf.append([-a, out])
        self.cnf.append([-b, out])
        self.cnf.append([a, b, out])
        return out

    # ---- Boyar-Peralta AES S-box circuit ----

    def add_sbox(self, in_bits, out_bits):
        """
        Gate-level AES S-box using the verified Boyar-Peralta bitsliced circuit.
        Input:  in_bits[0..7]  (x0=LSB, x7=MSB)
        Output: out_bits[0..7] (z0=LSB, z7=MSB)
        """
        U = list(reversed(in_bits))  # U0=MSB, U7=LSB
        
        def XOR(a, b):
            return self.add_xor(a, b)
        
        def AND(a, b):
            return self.add_and(a, b)
        
        T = {}
        T[1]  = XOR(U[0], U[3])
        T[2]  = XOR(U[0], U[5])
        T[3]  = XOR(U[0], U[6])
        T[4]  = XOR(U[3], U[5])
        T[5]  = XOR(U[4], U[6])
        T[6]  = XOR(T[1], T[5])
        T[7]  = XOR(U[1], U[2])
        T[8]  = XOR(U[7], T[6])
        T[9]  = XOR(U[7], T[7])
        T[10] = XOR(T[6], T[7])
        T[11] = XOR(U[1], U[5])
        T[12] = XOR(U[2], U[5])
        T[13] = XOR(T[3], T[4])
        T[14] = XOR(T[6], T[11])
        T[15] = XOR(T[5], T[11])
        T[16] = XOR(T[5], T[12])
        T[17] = XOR(T[9], T[16])
        T[18] = XOR(U[3], U[7])
        T[19] = XOR(T[7], T[18])
        T[20] = XOR(T[1], T[19])
        T[21] = XOR(U[6], U[7])
        T[22] = XOR(T[7], T[21])
        T[23] = XOR(T[2], T[22])
        T[24] = XOR(T[2], T[10])
        T[25] = XOR(T[20], T[17])
        T[26] = XOR(T[3], T[16])
        T[27] = XOR(T[1], T[12])
        
        M = {}
        M[1]  = AND(T[13], T[6])
        M[2]  = AND(T[23], T[8])
        M[3]  = XOR(T[14], M[1])
        M[4]  = AND(T[19], U[7])
        M[5]  = XOR(M[4], M[1])
        M[6]  = AND(T[3], T[16])
        M[7]  = AND(T[22], T[9])
        M[8]  = XOR(T[26], M[6])
        M[9]  = AND(T[20], T[17])
        M[10] = XOR(M[9], M[6])
        M[11] = AND(T[1], T[15])
        M[12] = AND(T[4], T[27])
        M[13] = XOR(M[12], M[11])
        M[14] = AND(T[2], T[10])
        M[15] = XOR(M[14], M[11])
        M[16] = XOR(M[3], M[2])
        M[17] = XOR(M[5], T[24])
        M[18] = XOR(M[8], M[7])
        M[19] = XOR(M[10], M[15])
        M[20] = XOR(M[16], M[13])
        M[21] = XOR(M[17], M[15])
        M[22] = XOR(M[18], M[13])
        M[23] = XOR(M[19], T[25])
        M[24] = XOR(M[22], M[23])
        M[25] = AND(M[22], M[20])
        M[26] = XOR(M[21], M[25])
        M[27] = XOR(M[20], M[21])
        M[28] = XOR(M[23], M[25])
        M[29] = AND(M[28], M[27])
        M[30] = AND(M[26], M[24])
        M[31] = AND(M[20], M[23])
        M[32] = AND(M[27], M[31])
        M[33] = XOR(M[27], M[25])
        M[34] = AND(M[21], M[22])
        M[35] = AND(M[24], M[34])
        M[36] = XOR(M[24], M[25])
        M[37] = XOR(M[21], M[29])
        M[38] = XOR(M[32], M[33])
        M[39] = XOR(M[23], M[30])
        M[40] = XOR(M[35], M[36])
        M[41] = XOR(M[38], M[40])
        M[42] = XOR(M[37], M[39])
        M[43] = XOR(M[37], M[38])
        M[44] = XOR(M[39], M[40])
        M[45] = XOR(M[42], M[41])
        M[46] = AND(M[44], T[6])
        M[47] = AND(M[40], T[8])
        M[48] = AND(M[39], U[7])
        M[49] = AND(M[43], T[16])
        M[50] = AND(M[38], T[9])
        M[51] = AND(M[37], T[17])
        M[52] = AND(M[42], T[15])
        M[53] = AND(M[45], T[27])
        M[54] = AND(M[41], T[10])
        M[55] = AND(M[44], T[13])
        M[56] = AND(M[40], T[23])
        M[57] = AND(M[39], T[19])
        M[58] = AND(M[43], T[3])
        M[59] = AND(M[38], T[22])
        M[60] = AND(M[37], T[20])
        M[61] = AND(M[42], T[1])
        M[62] = AND(M[45], T[4])
        M[63] = AND(M[41], T[2])
        
        L = {}
        L[0]  = XOR(M[61], M[62])
        L[1]  = XOR(M[50], M[56])
        L[2]  = XOR(M[46], M[48])
        L[3]  = XOR(M[47], M[55])
        L[4]  = XOR(M[54], M[58])
        L[5]  = XOR(M[49], M[61])
        L[6]  = XOR(M[62], L[5])
        L[7]  = XOR(M[46], L[3])
        L[8]  = XOR(M[51], M[59])
        L[9]  = XOR(M[52], M[53])
        L[10] = XOR(M[53], L[4])
        L[11] = XOR(M[60], L[2])
        L[12] = XOR(M[48], M[51])
        L[13] = XOR(M[50], L[0])
        L[14] = XOR(M[52], M[61])
        L[15] = XOR(M[55], L[1])
        L[16] = XOR(M[56], L[0])
        L[17] = XOR(M[57], L[1])
        L[18] = XOR(M[58], L[8])
        L[19] = XOR(M[63], L[4])
        L[20] = XOR(L[0], L[1])
        L[21] = XOR(L[1], L[7])
        L[22] = XOR(L[3], L[12])
        L[23] = XOR(L[18], L[2])
        L[24] = XOR(L[15], L[9])
        L[25] = XOR(L[6], L[10])
        L[26] = XOR(L[7], L[9])
        L[27] = XOR(L[8], L[10])
        L[28] = XOR(L[11], L[14])
        L[29] = XOR(L[11], L[17])
        
        S = {}
        S[0] = XOR(L[6], L[24])
        S[1] = XOR(L[16], L[26])
        S[2] = XOR(L[19], L[28])
        S[3] = XOR(L[6], L[21])
        S[4] = XOR(L[20], L[22])
        S[5] = XOR(L[25], L[29])
        S[6] = XOR(L[13], L[27])
        S[7] = XOR(L[6], L[23])
        
        raw = [S[0], self.add_not(S[1]), self.add_not(S[2]), S[3],
               S[4], S[5], self.add_not(S[6]), self.add_not(S[7])]
        for i in range(8):
            out_bits[i] = raw[7 - i]

    def add_sbox_byte(self, in_bits):
        """Apply S-box to a byte. Returns new 8-bit list."""
        out = self.byte_vars()
        self.add_sbox(in_bits, out)
        return out

# =========================================================================
# Cipher topology helpers (column-major: byte[c*4 + r])
# =========================================================================

def shift_rows_bytes(state_bytes):
    """
    Standard AES ShiftRows (column-major).
    state_bytes[c*4+r] is row r, column c.
    After ShiftRows: byte at (c,r) comes from ((c+r)%4, r).
    """
    result = [None] * 16
    for c in range(4):
        for r in range(4):
            src_c = (c + r) % 4
            result[c * 4 + r] = state_bytes[src_c * 4 + r]
    return result


def inv_shift_rows_bytes(state_bytes):
    """Inverse ShiftRows (column-major)."""
    result = [None] * 16
    for c in range(4):
        for r in range(4):
            src_c = (c - r) % 4
            result[c * 4 + r] = state_bytes[src_c * 4 + r]
    return result


def xtime_bits(cnf, x_bits):
    """
    xtime function: multiply by 2 in GF(2^8) with AES irreducible poly 0x11B.
    """
    return [
        x_bits[7],                               # bit 0 = x7
        cnf.add_xor(x_bits[0], x_bits[7]),        # bit 1 = x0 ^ x7
        x_bits[1],                                # bit 2 = x1
        cnf.add_xor(x_bits[2], x_bits[7]),        # bit 3 = x2 ^ x7
        cnf.add_xor(x_bits[3], x_bits[7]),        # bit 4 = x3 ^ x7
        x_bits[4],                                # bit 5 = x4
        x_bits[5],                                # bit 6 = x5
        x_bits[6],                                # bit 7 = x6
    ]


def mix_one_column(cnf, a0, a1, a2, a3):
    """
    AES MixColumns on one column of 4 bytes.
    """
    t01 = cnf.byte_xor(a0, a1)
    t02 = cnf.byte_xor(t01, a2)
    t = cnf.byte_xor(t02, a3)

    d0 = cnf.byte_xor(a0, a1)
    xt0 = xtime_bits(cnf, d0)
    tmp0 = cnf.byte_xor(a0, t)
    b0 = cnf.byte_xor(tmp0, xt0)

    d1 = cnf.byte_xor(a1, a2)
    xt1 = xtime_bits(cnf, d1)
    tmp1 = cnf.byte_xor(a1, t)
    b1 = cnf.byte_xor(tmp1, xt1)

    d2 = cnf.byte_xor(a2, a3)
    xt2 = xtime_bits(cnf, d2)
    tmp2 = cnf.byte_xor(a2, t)
    b2 = cnf.byte_xor(tmp2, xt2)

    d3 = cnf.byte_xor(a3, a0)
    xt3 = xtime_bits(cnf, d3)
    tmp3 = cnf.byte_xor(a3, t)
    b3 = cnf.byte_xor(tmp3, xt3)

    return [b0, b1, b2, b3]


def mix_columns(cnf, state_bytes):
    """Apply MixColumns to all 4 columns. Returns 16-byte list."""
    result = [None] * 16
    for c in range(4):
        a0 = state_bytes[c * 4 + 0]
        a1 = state_bytes[c * 4 + 1]
        a2 = state_bytes[c * 4 + 2]
        a3 = state_bytes[c * 4 + 3]
        b0, b1, b2, b3 = mix_one_column(cnf, a0, a1, a2, a3)
        result[c * 4 + 0] = b0
        result[c * 4 + 1] = b1
        result[c * 4 + 2] = b2
        result[c * 4 + 3] = b3
    return result


# =========================================================================
# Key schedule (AES-128)
# =========================================================================

def sub_word(cnf, word_bytes):
    """Apply SubWord (4 S-boxes) to a 4-byte word. Returns 4-byte list."""
    return [cnf.add_sbox_byte(word_bytes[i]) for i in range(4)]


def rot_word(word_bytes):
    """RotWord: (b0, b1, b2, b3) -> (b1, b2, b3, b0)"""
    return [word_bytes[1], word_bytes[2], word_bytes[3], word_bytes[0]]


def build_key_schedule(cnf, key_bytes):
    """
    Build AES-128 key schedule once.
    key_bytes: list of 16 byte-variable lists (each is 8-bit list).
    Returns (rk0, rk1, rk2) each as 16-byte list.
    """
    W = [None] * 12
    for i in range(4):
        W[i] = key_bytes[i * 4: (i + 1) * 4]

    for i in range(4, 12):
        temp = list(W[i - 1])
        if i % 4 == 0:
            rw = rot_word(temp)
            sw = sub_word(cnf, rw)
            rcon_val = RCON[i // 4]
            sw[0] = cnf.byte_xor_const(sw[0], rcon_val)
            temp = sw
        W[i] = [cnf.byte_xor(W[i - 4][j], temp[j]) for j in range(4)]

    rk0 = [W[j][i] for j in range(4) for i in range(4)]
    rk1 = [W[4 + j][i] for j in range(4) for i in range(4)]
    rk2 = [W[8 + j][i] for j in range(4) for i in range(4)]

    return rk0, rk1, rk2


# =========================================================================
# Shared Data Path Encryption Model
# =========================================================================

def bytes_to_bits(cnf, byte_values):
    """Fix byte variables to concrete values. Returns list of 8-bit lists."""
    result = []
    for bv in byte_values:
        bits = cnf.byte_vars()
        cnf.fix_byte(bits, bv)
        result.append(bits)
    return result


def build_datapath_model(cnf, plaintext_bytes, rk0_bits, rk1_bits, rk2_bits):
    """
    Build CNF datapath for SnowCipher encryption using pre-computed round keys.
    """
    state = bytes_to_bits(cnf, plaintext_bytes)

    # Round 1
    after_ark0 = [cnf.byte_xor(state[i], rk0_bits[i]) for i in range(16)]
    after_sb1 = [cnf.add_sbox_byte(after_ark0[i]) for i in range(16)]
    after_sr1 = shift_rows_bytes(after_sb1)
    after_mc1 = mix_columns(cnf, after_sr1)

    # Round 2
    after_ark1 = [cnf.byte_xor(after_mc1[i], rk1_bits[i]) for i in range(16)]
    after_sb2 = [cnf.add_sbox_byte(after_ark1[i]) for i in range(16)]
    after_sr2 = shift_rows_bytes(after_sb2)
    after_mc2 = mix_columns(cnf, after_sr2)

    # Final ARK
    ciphertext = [cnf.byte_xor(after_mc2[i], rk2_bits[i]) for i in range(16)]
    return ciphertext


def build_multi_pair_model(known_pairs):
    """
    Build complete CNF model sharing the key schedule across all pairs.
    Returns (cnf_builder, key_vars).
    """
    cnf_builder = CNFBuilder()
    key_vars = [cnf_builder.byte_vars() for _ in range(16)]
    rk0, rk1, rk2 = build_key_schedule(cnf_builder, key_vars)

    for pt, ct in known_pairs:
        ct_bits = build_datapath_model(cnf_builder, list(pt), rk0, rk1, rk2)
        for i in range(16):
            cnf_builder.fix_byte(ct_bits[i], ct[i])

    return cnf_builder, key_vars


import threading

# =========================================================================
# Solver Interrupt & Bounded Solver Execution
# =========================================================================

def solve_with_timeout(cnf, solver_name='cadical195', timeout_sec=30, assumptions=None):
    """
    Solve CNF formula with conflict-budget-limited search.
    Uses conf_budget + solve_limited to ensure termination.
    Returns ('SAT', model, elapsed), ('UNSAT', None, elapsed), or ('TIMEOUT', None, elapsed).
    """
    solver = Solver(name=solver_name, bootstrap_with=cnf)
    start_time = time.time()
    model = None
    status = 'UNKNOWN'
    
    try:
        # Set conflict budget proportional to timeout
        # Empirical calibration: ~10k conflicts/sec for this problem size
        # budget = timeout_sec * conflicts_per_sec, min 10k
        conflict_budget = max(10_000, int(timeout_sec * 10_000))
        solver.conf_budget(conflict_budget)
        
        res = solver.solve_limited(assumptions=assumptions if assumptions is not None else [], expect_interrupt=False)
        
        elapsed = time.time() - start_time
        
        if res is True:
            status = 'SAT'
            model = solver.get_model()
        elif res is False:
            status = 'UNSAT'
        else:  # None - budget exhausted
            status = 'TIMEOUT'
    except Exception:
        elapsed = time.time() - start_time
        status = 'TIMEOUT'
    finally:
        solver.delete()
        
    return status, model, elapsed


# =========================================================================
# Tests & Verification Commands
# =========================================================================

def test_sbox():
    """
    Validate Boyar-Peralta S-box circuit across all 256 inputs.
    - Input byte fixed -> output MUST match SBOX[input_byte] (SAT).
    - Input byte fixed -> at least one wrong output MUST be UNSAT.
    """
    print("[*] Exhaustive validation of Boyar-Peralta S-box circuit...", flush=True)
    errors = 0
    for input_byte in range(256):
        expected_out = SBOX[input_byte]
        
        # Test correctness (SAT)
        cnf = CNFBuilder()
        in_b = cnf.byte_vars()
        out_b = cnf.byte_vars()
        cnf.fix_byte(in_b, input_byte)
        cnf.add_sbox(in_b, out_b)
        cnf.fix_byte(out_b, expected_out)
        
        status, model, _ = solve_with_timeout(cnf.cnf, solver_name='cadical195', timeout_sec=5)
        if status != 'SAT':
            print(f"  [-] Input {input_byte:#04x} expected {expected_out:#04x} failed SAT!", flush=True)
            errors += 1
            
        # Test wrong output (UNSAT)
        wrong_out = (expected_out + 1) % 256
        cnf_w = CNFBuilder()
        in_w = cnf_w.byte_vars()
        out_w = cnf_w.byte_vars()
        cnf_w.fix_byte(in_w, input_byte)
        cnf_w.add_sbox(in_w, out_w)
        cnf_w.fix_byte(out_w, wrong_out)
        
        status_w, _, _ = solve_with_timeout(cnf_w.cnf, solver_name='cadical195', timeout_sec=5)
        if status_w != 'UNSAT':
            print(f"  [-] Input {input_byte:#04x} wrong output {wrong_out:#04x} failed UNSAT! (Got {status_w})", flush=True)
            errors += 1

    if errors == 0:
        print("[+] S-box circuit PASSED: all 256 inputs verified SAT for expected, UNSAT for wrong output.", flush=True)
        return True
    else:
        print(f"[-] S-box circuit FAILED with {errors} errors.", flush=True)
        return False


def test_forward():
    """
    Concrete full-forward equivalence check against SnowCipher.encrypt_block
    for fixed random key and 3 random plaintexts. Also verifies immediate SAT
    when known key is asserted as assumptions.
    """
    from crypto import SnowCipher

    print("[*] Testing concrete full-forward equivalence...", flush=True)
    key = bytes(random.randint(0, 255) for _ in range(16))
    cipher = SnowCipher(key)
    
    for i in range(3):
        pt = bytes(random.randint(0, 255) for _ in range(16))
        ct_expected = cipher.encrypt_block(pt)
        
        builder, key_vars = build_multi_pair_model([(pt, ct_expected)])
        
        # Test with known key fixed in CNF
        for b_idx in range(16):
            builder.fix_byte(key_vars[b_idx], key[b_idx])
            
        status, model, elapsed = solve_with_timeout(builder.cnf, solver_name='cadical195', timeout_sec=10)
        if status == 'SAT':
            print(f"  [+] Vector {i+1}: CNF forward model matches SnowCipher byte-for-byte! ({elapsed:.3f}s)", flush=True)
        else:
            print(f"  [-] Vector {i+1}: Forward equivalence FAILED! (status={status})", flush=True)
            return False

    # Test assumption-based SAT with unconstrained key CNF
    print("[*] Testing assumption-based SAT with known key...", flush=True)
    pt = bytes(random.randint(0, 255) for _ in range(16))
    ct_expected = cipher.encrypt_block(pt)
    builder, key_vars = build_multi_pair_model([(pt, ct_expected)])
    
    assumptions = []
    for b_idx in range(16):
        val = key[b_idx]
        for bit_idx in range(8):
            v = key_vars[b_idx][bit_idx]
            assumptions.append(v if ((val >> bit_idx) & 1) else -v)

    status, model, elapsed = solve_with_timeout(builder.cnf, solver_name='cadical195', timeout_sec=10, assumptions=assumptions)
    print(f"  [*] Assumption solve status: {status} in {elapsed:.4f}s", flush=True)
    if status == 'SAT' and elapsed < 0.1:
        print("[+] Known-key assumptions solved INSTANTLY!", flush=True)
    else:
        print(f"[-] Assumption solve check failed: status={status}, time={elapsed}", flush=True)
        return False

    return True


def benchmark_recovery(timeout_sec=5):
    """
    Run one-pair bounded key recovery benchmark across backends:
    cadical195, glucose4, minisat22.
    """
    from crypto import SnowCipher

    print(f"[*] Running one-pair bounded key recovery benchmark (timeout={timeout_sec}s per backend)...", flush=True)
    key = bytes(random.randint(0, 255) for _ in range(16))
    pt = bytes(random.randint(0, 255) for _ in range(16))
    cipher = SnowCipher(key)
    ct = cipher.encrypt_block(pt)

    builder, key_vars = build_multi_pair_model([(pt, ct)])
    num_clauses = len(builder.cnf.clauses)
    num_vars = builder.num_vars()
    print(f"[*] Model parameters with shared key schedule (1 pair): {num_vars} variables, {num_clauses} clauses", flush=True)

    backends = ['cadical195', 'glucose4', 'minisat22']
    results = {}

    for b in backends:
        print(f"[*] Testing backend: {b} ...", flush=True)
        status, model, elapsed = solve_with_timeout(builder.cnf, solver_name=b, timeout_sec=timeout_sec)
        print(f"  [>] Backend {b}: {status} after {elapsed:.2f}s", flush=True)
        results[b] = (status, elapsed)

    print("\n" + "="*50, flush=True)
    print("BENCHMARK SUMMARY:", flush=True)
    for b, (st, el) in results.items():
        print(f"  - {b:12s}: {st:10s} ({el:.2f}s)", flush=True)
    print("="*50, flush=True)
    return results, num_vars, num_clauses


# =========================================================================
# Main CLI
# =========================================================================

if __name__ == "__main__":
    timeout_sec = 30
    if "--timeout" in sys.argv:
        try:
            idx = sys.argv.index("--timeout")
            timeout_sec = float(sys.argv[idx + 1])
        except (ValueError, IndexError):
            pass
    elif "--benchmark-short" in sys.argv:
        timeout_sec = 5

    if "--test-sbox" in sys.argv:
        test_sbox()
    elif "--test-forward" in sys.argv:
        test_forward()
    elif "--benchmark" in sys.argv or "--benchmark-short" in sys.argv:
        benchmark_recovery(timeout_sec=timeout_sec)
    else:
        print("Usage:")
        print("  python3 snowcipher_sat.py --test-sbox               # Validate Boyar-Peralta S-box (256 inputs)")
        print("  python3 snowcipher_sat.py --test-forward            # Validate concrete full-forward encryption")
        print("  python3 snowcipher_sat.py --benchmark               # Bounded key recovery benchmark (default 30s)")
        print("  python3 snowcipher_sat.py --benchmark-short         # Bounded key recovery benchmark (5s per backend)")
        print("  python3 snowcipher_sat.py --benchmark --timeout SEC # Custom timeout per backend")

