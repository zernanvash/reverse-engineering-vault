"""
Z3 model of SnowCipher (2-round AES-like cipher).
All operations on z3 BitVec(8) expressions for symbolic execution.
"""
from z3 import BitVec, BitVecVal, If, Extract, Concat, Solver, sat, BitVecSort, LShR

# AES S-box (standard)
SBOX = tuple(
    i for i in (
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
)

RCON = [0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]


def sb_lookup(x):
    """AES S-box via If-then-else chain (x is BitVec(8))."""
    result = BitVecVal(SBOX[0], 8)
    for i in range(1, 256):
        result = If(x == BitVecVal(i, 8), BitVecVal(SBOX[i], 8), result)
    return result


def xtime(a):
    """Multiply by 2 in GF(2^8) with AES poly 0x11B. a is BitVec(8)."""
    return If((a & 0x80) != 0, (a << 1) ^ BitVecVal(0x1B, 8), (a << 1))


def b2m(data):
    """Convert 16 bytes to 4x4 column-major matrix."""
    # data[0..3] -> column 0, data[4..7] -> column 1, etc.
    # Each column has 4 rows: row 0 = data[col*4], row 1 = data[col*4+1], ...
    return [[data[4 * c + r] for r in range(4)] for c in range(4)]


def m2b(matrix):
    """Convert 4x4 column-major matrix to flat list of 16."""
    return [matrix[c][r] for c in range(4) for r in range(4)]


def add_round_key(state, rk):
    """XOR state with round key matrix."""
    return [[state[c][r] ^ rk[c][r] for r in range(4)] for c in range(4)]


def sub_bytes(state):
    """Apply S-box to each byte."""
    return [[sb_lookup(state[c][r]) for r in range(4)] for c in range(4)]


def shift_rows(state):
    """
    Standard AES ShiftRows.
    Row 0: no shift, Row 1: shift left by 1, Row 2: shift left by 2, Row 3: shift left by 3.
    In column-major: state[col][row] -> state[(col+row)%4][row]
    """
    return [[state[(c + r) % 4][r] for r in range(4)] for c in range(4)]


def mix_columns(state):
    """Standard AES MixColumns on each column."""
    result = [[None] * 4 for _ in range(4)]
    for c in range(4):
        a0, a1, a2, a3 = state[c]
        t = a0 ^ a1 ^ a2 ^ a3
        u = a0
        result[c][0] = a0 ^ t ^ xtime(a0 ^ a1)
        result[c][1] = a1 ^ t ^ xtime(a1 ^ a2)
        result[c][2] = a2 ^ t ^ xtime(a2 ^ a3)
        result[c][3] = a3 ^ t ^ xtime(a3 ^ u)
    return result


def key_expansion_z3(key_flat):
    """
    AES-128 key schedule in Z3.
    key_flat: list of 16 BitVec(8) values for master key.
    Returns (rk0, rk1, rk2) as 4x4 matrices.
    """
    # Pack 4 bytes into a 32-bit word (big-endian: byte0 is MSB)
    W = []
    for i in range(4):
        w = Concat(key_flat[4*i], key_flat[4*i+1], key_flat[4*i+2], key_flat[4*i+3])
        W.append(w)

    def rot_word(w):
        """RotWord: (b0,b1,b2,b3) -> (b1,b2,b3,b0). Left rotate 8 bits.
        
        For big-endian word b0|b1|b2|b3, RotWord gives b1|b2|b3|b0.
        This is (w << 8) | LShR(w, 24) in bitvector arithmetic.
        Use LShR for LOGICAL right shift (Z3 >> is arithmetic).
        """
        return (w << 8) | LShR(w, 24)

    def sub_word(w):
        """SubWord: apply S-box to each byte of word."""
        return Concat(
            sb_lookup(Extract(31, 24, w)),
            sb_lookup(Extract(23, 16, w)),
            sb_lookup(Extract(15, 8, w)),
            sb_lookup(Extract(7, 0, w))
        )

    # Expand to 12 words
    for i in range(4, 12):
        temp = W[i-1]
        if i % 4 == 0:
            # RCON is applied to MSB (byte 0) of word: RCON as 32-bit = rcon << 24
            rcon_val = BitVecVal(RCON[i//4] << 24, 32)
            temp = sub_word(rot_word(temp)) ^ rcon_val
        W.append(W[i-4] ^ temp)

    def words_to_rk(words):
        """Convert 4 32-bit words to 4x4 column-major matrix."""
        matrix = [[None] * 4 for _ in range(4)]
        for j in range(4):
            w = words[j]
            for r in range(4):
                matrix[j][r] = Extract(31 - 8*r, 24 - 8*r, w)
        return matrix

    rk0 = words_to_rk(W[0:4])
    rk1 = words_to_rk(W[4:8])
    rk2 = words_to_rk(W[8:12])
    return rk0, rk1, rk2


def encrypt_block_z3(block_bytes, key_bytes):
    """
    Full 2-round encryption in Z3.
    block_bytes: list of 16 ints or BitVec(8) values.
    key_bytes: list of 16 BitVec(8) values.
    Returns list of 16 BitVec(8) values for ciphertext.
    """
    state = b2m(list(block_bytes))
    rk0, rk1, rk2 = key_expansion_z3(key_bytes)

    # Round 1
    state = add_round_key(state, rk0)
    state = sub_bytes(state)
    state = shift_rows(state)
    state = mix_columns(state)

    # Round 2
    state = add_round_key(state, rk1)
    state = sub_bytes(state)
    state = shift_rows(state)
    state = mix_columns(state)

    # Final AddRoundKey
    state = add_round_key(state, rk2)

    return m2b(state)


def solve_key(pairs):
    """
    Solve for master key using known (P,C) pairs.
    pairs: list of (plaintext_bytes_16, ciphertext_bytes_16)
    Returns 16-byte key or None.
    """
    key_bytes = [BitVec(f'k{i}', 8) for i in range(16)]

    solver = Solver()
    solver.set("timeout", 600000)  # 10 minutes

    for idx, (pt, ct) in enumerate(pairs[:3]):  # Use up to 3 pairs
        ct_z3 = encrypt_block_z3(list(pt), key_bytes)
        for i in range(16):
            solver.add(ct_z3[i] == BitVecVal(ct[i], 8))

    print(f"[*] Z3 solver: {len(solver.assertions())} assertions, {len(pairs[:3])} pairs")
    print(f"[*] Starting Z3 (timeout=10min)...")

    import time
    start = time.time()
    result = solver.check()
    elapsed = time.time() - start
    print(f"[*] Z3 returned: {result} after {elapsed:.1f}s")

    if result == sat:
        model = solver.model()
        key = bytes([model[key_bytes[i]].as_long() for i in range(16)])
        print(f"[+] Master key: {key.hex()}")
        return key

    print(f"[-] Z3 failed to find key: {result}")
    return None
