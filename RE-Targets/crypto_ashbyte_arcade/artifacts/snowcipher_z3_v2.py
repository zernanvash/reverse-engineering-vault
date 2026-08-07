#!/usr/bin/env python3
"""
snowcipher_z3_v2.py — Key recovery for SnowCipher using Z3
with Function-based S-box encoding (not If-cascade).
Uses 16 known (P,C) pairs and Z3's bit-blasting.
"""
import sys, os, time, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z3 import *

SBOX = (
    0x63,0x7C,0x77,0x7B,0xF2,0x6B,0x6F,0xC5,0x30,0x01,0x67,0x2B,0xFE,0xD7,0xAB,0x76,
    0xCA,0x82,0xC9,0x7D,0xFA,0x59,0x47,0xF0,0xAD,0xD4,0xA2,0xAF,0x9C,0xA4,0x72,0xC0,
    0xB7,0xFD,0x93,0x26,0x36,0x3F,0xF7,0xCC,0x34,0xA5,0xE5,0xF1,0x71,0xD8,0x31,0x15,
    0x04,0xC7,0x23,0xC3,0x18,0x96,0x05,0x9A,0x07,0x12,0x80,0xE2,0xEB,0x27,0xB2,0x75,
    0x09,0x83,0x2C,0x1A,0x1B,0x6E,0x5A,0xA0,0x52,0x3B,0xD6,0xB3,0x29,0xE3,0x2F,0x84,
    0x53,0xD1,0x00,0xED,0x20,0xFC,0xB1,0x5B,0x6A,0xCB,0xBE,0x39,0x4A,0x4C,0x58,0xCF,
    0xD0,0xEF,0xAA,0xFB,0x43,0x4D,0x33,0x85,0x45,0xF9,0x02,0x7F,0x50,0x3C,0x9F,0xA8,
    0x51,0xA3,0x40,0x8F,0x92,0x9D,0x38,0xF5,0xBC,0xB6,0xDA,0x21,0x10,0xFF,0xF3,0xD2,
    0xCD,0x0C,0x13,0xEC,0x5F,0x97,0x44,0x17,0xC4,0xA7,0x7E,0x3D,0x64,0x5D,0x19,0x73,
    0x60,0x81,0x4F,0xDC,0x22,0x2A,0x90,0x88,0x46,0xEE,0xB8,0x14,0xDE,0x5E,0x0B,0xDB,
    0xE0,0x32,0x3A,0x0A,0x49,0x06,0x24,0x5C,0xC2,0xD3,0xAC,0x62,0x91,0x95,0xE4,0x79,
    0xE7,0xC8,0x37,0x6D,0x8D,0xD5,0x4E,0xA9,0x6C,0x56,0xF4,0xEA,0x65,0x7A,0xAE,0x08,
    0xBA,0x78,0x25,0x2E,0x1C,0xA6,0xB4,0xC6,0xE8,0xDD,0x74,0x1F,0x4B,0xBD,0x8B,0x8A,
    0x70,0x3E,0xB5,0x66,0x48,0x03,0xF6,0x0E,0x61,0x35,0x57,0xB9,0x86,0xC1,0x1D,0x9E,
    0xE1,0xF8,0x98,0x11,0x69,0xD9,0x8E,0x94,0x9B,0x1E,0x87,0xE9,0xCE,0x55,0x28,0xDF,
    0x8C,0xA1,0x89,0x0D,0xBF,0xE6,0x42,0x68,0x41,0x99,0x2D,0x0F,0xB0,0x54,0xBB,0x16,
)
RCON = [0x00,0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1B,0x36]

def xtime(a):
    return If((a & 0x80) != 0, (a << 1) ^ BitVecVal(0x1B, 8), (a << 1))

def b2m(data):
    return [[data[4*c+r] for r in range(4)] for c in range(4)]

def m2b(matrix):
    return [matrix[c][r] for c in range(4) for r in range(4)]

def ark(state, rk):
    return [[state[c][r] ^ rk[c][r] for r in range(4)] for c in range(4)]

def sb(state, sbox_fn):
    return [[sbox_fn(state[c][r]) for r in range(4)] for c in range(4)]

def sr(state):
    return [[state[(c+r)%4][r] for r in range(4)] for c in range(4)]

def mc(state):
    result = [[None]*4 for _ in range(4)]
    for c in range(4):
        a0,a1,a2,a3 = state[c]
        t = a0 ^ a1 ^ a2 ^ a3
        u = a0
        result[c][0] = a0 ^ t ^ xtime(a0 ^ a1)
        result[c][1] = a1 ^ t ^ xtime(a1 ^ a2)
        result[c][2] = a2 ^ t ^ xtime(a2 ^ a3)
        result[c][3] = a3 ^ t ^ xtime(a3 ^ u)
    return result

def build_model(sbox_fn, key, pairs, solver):
    """Add encryption constraints for all pairs."""
    for pt, ct in pairs:
        state = b2m([BitVecVal(b, 8) for b in pt])
        # Key expansion inline (reuses same key variables)
        W = []
        for i in range(4):
            w = Concat(key[4*i], key[4*i+1], key[4*i+2], key[4*i+3])
            W.append(w)
        for i in range(4, 12):
            temp = W[i-1]
            if i % 4 == 0:
                rw = (temp << 8) | LShR(temp, 24)
                sw = Concat(sbox_fn(Extract(31,24,rw)), sbox_fn(Extract(23,16,rw)),
                            sbox_fn(Extract(15,8,rw)), sbox_fn(Extract(7,0,rw)))
                sw ^= BitVecVal(RCON[i//4] << 24, 32)
                temp = sw
            W.append(W[i-4] ^ temp)

        def w2rk(words):
            m = [[None]*4 for _ in range(4)]
            for j in range(4):
                w = words[j]
                for r in range(4):
                    m[j][r] = Extract(31-8*r, 24-8*r, w)
            return m
        
        rk0 = w2rk(W[0:4])
        rk1 = w2rk(W[4:8])
        rk2 = w2rk(W[8:12])

        state = ark(state, rk0)
        state = sb(state, sbox_fn)
        state = sr(state)
        state = mc(state)
        state = ark(state, rk1)
        state = sb(state, sbox_fn)
        state = sr(state)
        state = mc(state)
        state = ark(state, rk2)

        ct_z3 = m2b(state)
        for i in range(16):
            solver.add(ct_z3[i] == BitVecVal(ct[i], 8))

def recover_key(pairs, timeout_sec=600):
    """Recover AES-128 key from (P,C) pairs using Z3 with function-based S-box."""
    solver = Solver()
    solver.set("timeout", timeout_sec * 1000)

    # S-box as Z3 function (NOT if-cascade)
    sbox_fn = Function('sbox', BitVecSort(8), BitVecSort(8))
    for i in range(256):
        solver.add(sbox_fn(BitVecVal(i, 8)) == BitVecVal(SBOX[i], 8))

    # Key variables
    key = [BitVec(f'k{i}', 8) for i in range(16)]

    # Build model
    build_model(sbox_fn, key, pairs, solver)
    print(f"[*] Z3: {len(solver.assertions())} assertions, {len(pairs)} pairs")
    print(f"[*] Starting (timeout={timeout_sec}s)...")

    start = time.time()
    result = solver.check()
    elapsed = time.time() - start
    print(f"[*] Result: {result} after {elapsed:.1f}s")

    if result == sat:
        model = solver.model()
        key_bytes = bytes([model.eval(key[i]).as_long() for i in range(16)])
        print(f"[+] Key: {key_bytes.hex()}")
        return key_bytes, elapsed
    print(f"[-] Failed: {result}")
    return None, elapsed

def test_local():
    from crypto import SnowCipher
    for trial in range(1):
        key = bytes(random.randint(0,255) for _ in range(16))
        cipher = SnowCipher(key)
        # Generate 2 pairs
        pairs = []
        for _ in range(2):
            pt = bytes(random.randint(0,255) for _ in range(16))
            ct = cipher.encrypt_block(pt)
            pairs.append((pt, ct))
        print(f"[*] Trial {trial+1}: key={key.hex()}")
        k2, _ = recover_key(pairs, timeout_sec=120)
        if k2 == key:
            print("[+] SUCCESS")
        else:
            print(f"[-] Key mismatch: {k2.hex() if k2 else 'None'}")

def remote_recover():
    from client import start_session, collect_pairs, load_save, winning_state
    from crypto import SnowCipher
    print("[*] Starting session...")
    sid = start_session()
    print(f"[*] Session: {sid}")
    print("[*] Collecting pairs...")
    sid, pairs, pad_ct = collect_pairs(sid)
    print(f"[*] {len(pairs)} pairs")
    
    k, elapsed = recover_key(pairs[:3], timeout_sec=600)
    if k is None:
        print("[-] Key recovery failed")
        return None
    
    cipher = SnowCipher(k)
    for p_idx, (pt_v, ct_v) in enumerate(pairs[:3]):
        if cipher.encrypt_block(pt_v) != ct_v:
            print(f"[-] Verification failed on pair {p_idx}")
            return None
    print("[+] Key verified")
    
    ws = winning_state()
    ws_ct = cipher.encrypt_block(ws)
    forge = ws_ct + pad_ct
    result = load_save(sid, forge)
    print(f"[*] Response: {json.dumps(result, indent=2)}")
    if result.get("win"):
        flag = result["flag"]
        print(f"\n[FLAG] {flag}")
        with open(os.path.join(os.path.dirname(__file__),"flag.txt"), "w") as f:
            f.write(flag+"\n")
        return flag
    return None

if __name__ == "__main__":
    if "--test" in sys.argv:
        test_local()
    elif "--recover" in sys.argv:
        remote_recover()
    else:
        print("Usage: python3 snowcipher_z3_v2.py --test|--recover")
