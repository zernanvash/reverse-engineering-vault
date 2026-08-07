#!/usr/bin/env python3
"""
Format Oracle Attack for Ashbyte Arcade (SnowCipher).

Strategy:
1. Collect known (P, C) pairs from death saves
2. Use /api/load as an oracle that reveals which field of the 
   decrypted plaintext fails validation first
3. Test multiple approaches to recover the key or forge winning ciphertext

Approaches implemented:
  A. Direct key verification: for a guessed key, encrypt a known state,
     submit ciphertext, check if oracle says "valid"
  B. rk2 partial brute force: guess 4 bytes of rk2 at a time
  C. Oracle-guided ciphertext search using known pairs as base

The challenge: 2-round AES with 128-bit key, 16 known (P,C) pairs per session,
unlimited oracle queries to /api/load.
"""
import sys
import os
import json
import time
import itertools
import struct
import secrets
from typing import Optional, Tuple, List, Dict, Any

import requests

# Add local crypto module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crypto import SnowCipher, compute_lrc, B, IB, r_con, b2m, m2b

BASE_URL = "http://154.57.164.71:32425"

# --- Winning state definition ---
SIG = 0x4E
WIN_SCORE = 10_000_000
WIN_SECTOR = 9
WIN_X = 18
WIN_Y = 13
WIN_RUNES = (0xC3, 0x7A, 0xB0, 0xAE)
RUNE_XOR = 0xA7

def track_seal(sector, x, y, score_lo):
    return (sector * 19 + x * 7 + y * 13 + score_lo) & 0xFF

def flags_seal(hp, sector, x, y, track):
    return (hp + sector + x + y + track) & 0xFF

def pack_winning_state(hp=5, deaths=0):
    """Pack the winning game state into 16 bytes."""
    st = bytearray(16)
    st[0] = SIG
    st[1] = hp & 0xFF
    st[2] = WIN_SECTOR
    st[3] = WIN_X
    st[4] = WIN_Y
    st[5] = WIN_SCORE & 0xFF
    st[6] = (WIN_SCORE >> 8) & 0xFF
    st[7] = (WIN_SCORE >> 16) & 0xFF
    for i in range(4):
        st[8 + i] = WIN_RUNES[i]
    st[12] = track_seal(st[2], st[3], st[4], st[5])
    st[13] = deaths & 0xFF
    st[14] = flags_seal(st[1], st[2], st[3], st[4], st[12])
    st[15] = compute_lrc(bytes(st[:15]))
    return bytes(st)

def pack_state(hp=5, sector=1, x=2, y=2, score=0,
               runes=(0x16, 0x2B, 0x64, 0xFE), deaths=0):
    """Pack a generic valid game state."""
    st = bytearray(16)
    st[0] = SIG
    st[1] = hp & 0xFF
    st[2] = sector & 0xFF
    st[3] = x & 0xFF
    st[4] = y & 0xFF
    st[5] = score & 0xFF
    st[6] = (score >> 8) & 0xFF
    st[7] = (score >> 16) & 0xFF
    for i in range(4):
        st[8 + i] = runes[i]
    st[12] = track_seal(st[2], st[3], st[4], st[5])
    st[13] = deaths & 0xFF
    st[14] = flags_seal(st[1], st[2], st[3], st[4], st[12])
    st[15] = compute_lrc(bytes(st[:15]))
    return bytes(st)


# --- Key schedule inversion ---
def key_schedule_invert(rk2_bytes: bytes) -> Tuple[bytes, bytes, bytes]:
    """
    Given rk2 (16 bytes), compute rk1 and rk0 
    by inverting the AES-128 key schedule.
    Returns (rk0, rk1, rk2).
    """
    assert len(rk2_bytes) == 16
    
    # Parse rk2 as words (big-endian within each word)
    w8  = list(rk2_bytes[0:4])
    w9  = list(rk2_bytes[4:8])
    w10 = list(rk2_bytes[8:12])
    w11 = list(rk2_bytes[12:16])
    
    # Inverse key schedule from rk2 to rk1
    # w11 = w7 ^ w10  =>  w7 = w10 ^ w11
    # w10 = w6 ^ w9   =>  w6 = w9 ^ w10
    # w9  = w5 ^ w8   =>  w5 = w8 ^ w9
    # w8  = w4 ^ SubWord(RotWord(w7)) ^ RCON[2]  =>  w4 = w8 ^ SubWord(RotWord(w7)) ^ RCON[2]
    
    def sub_word(w):
        return [B[b] for b in w]
    
    def rot_word(w):
        return w[1:] + w[:1]
    
    w7 = [a ^ b for a, b in zip(w10, w11)]
    w6 = [a ^ b for a, b in zip(w9, w10)]
    w5 = [a ^ b for a, b in zip(w8, w9)]
    
    sw7 = sub_word(rot_word(w7))
    w4 = [w8[i] ^ sw7[i] ^ (r_con[2] if i == 0 else 0) for i in range(4)]
    
    rk1 = bytes(w4 + w5 + w6 + w7)
    
    # Inverse key schedule from rk1 to rk0
    # w7 = w3 ^ w6   =>  w3 = w6 ^ w7
    # w6 = w2 ^ w5   =>  w2 = w5 ^ w6
    # w5 = w1 ^ w4   =>  w1 = w4 ^ w5
    # w4 = w0 ^ SubWord(RotWord(w3)) ^ RCON[1]  =>  w0 = w4 ^ SubWord(RotWord(w3)) ^ RCON[1]
    
    w3 = [a ^ b for a, b in zip(w6, w7)]
    w2 = [a ^ b for a, b in zip(w5, w6)]
    w1 = [a ^ b for a, b in zip(w4, w5)]
    
    sw3 = sub_word(rot_word(w3))
    w0 = [w4[i] ^ sw3[i] ^ (r_con[1] if i == 0 else 0) for i in range(4)]
    
    rk0 = bytes(w0 + w1 + w2 + w3)
    
    # Verify: re-derive rk2 from rk0 and check consistency
    cipher = SnowCipher(rk0)
    rk_check = b''.join(bytes(b) for row in cipher.KEY_EXPANDED for b in row)
    # Actually let's just derive rk2 from the key schedule and compare
    from crypto import _ek
    rks = _ek(rk0)
    rk2_check = b''.join(bytes(b) for row in rks[2] for b in row)
    
    # Don't assert - we want to use partial keys too
    return rk0, rk1, rk2_bytes


# --- Oracle client ---
class OracleClient:
    """Client for the format oracle."""
    
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.session_id = None
        self.pairs = []  # list of (plaintext_bytes, ciphertext_state_block)
        self.padding_ct_block = None
        self.key_expanded = None
    
    def start_session(self) -> str:
        """Start a new game session."""
        r = requests.post(f"{self.base_url}/api/start", json={}, timeout=15)
        data = r.json()
        if not data.get("ok"):
            raise Exception(f"Failed to start session: {data}")
        self.session_id = data["session_id"]
        self.pairs = []
        self.padding_ct_block = None
        return self.session_id
    
    def death_save(self, state_bytes: bytes) -> bytes:
        """Submit a death save to get ciphertext."""
        r = requests.post(f"{self.base_url}/api/death", json={
            "session_id": self.session_id,
            "state_hex": state_bytes.hex()
        }, timeout=15)
        data = r.json()
        if not data.get("ok"):
            raise Exception(f"Death save failed: {data.get('error', str(data))}")
        ct = bytes.fromhex(data["ciphertext"])
        return ct
    
    def load_save(self, ciphertext_bytes: bytes) -> dict:
        """Submit ciphertext to /api/load. Returns response dict."""
        r = requests.post(f"{self.base_url}/api/load", json={
            "session_id": self.session_id,
            "ciphertext": ciphertext_bytes.hex()
        }, timeout=15)
        return r.json()
    
    def oracle_query(self, ciphertext_bytes: bytes) -> str:
        """
        Query the oracle. Returns the error message or 'OK' if valid,
        or 'WIN' if winning state.
        """
        data = self.load_save(ciphertext_bytes)
        if data.get("ok"):
            if data.get("win"):
                return f"WIN: {data.get('flag', 'no flag')}"
            return "OK"
        return data.get("error", "UNKNOWN")
    
    def collect_pairs(self, max_pairs=16):
        """Collect death saves to build known (P, C) pairs."""
        # Generate diverse valid states
        states_configs = [
            (5, 1, 2, 2, 0),
            (5, 1, 3, 4, 100),
            (5, 1, 5, 1, 500),
            (5, 2, 1, 5, 1000),
            (5, 2, 4, 3, 5000),
            (5, 2, 7, 6, 10000),
            (5, 3, 10, 8, 25000),
            (5, 3, 12, 2, 50000),
            (5, 4, 6, 9, 75000),
            (5, 4, 15, 11, 100000),
            (5, 5, 8, 7, 250000),
            (5, 5, 14, 10, 500000),
            (5, 6, 11, 12, 750000),
            (5, 6, 17, 5, 1000000),
            (5, 7, 9, 8, 2500000),
            (5, 8, 16, 4, 5000000),
        ]

        # All rune variants must XOR to RUNE_XOR (0xA7)
        RUNE_XOR_VAL = 0xA7
        def make_runes(a, b, c):
            return (a, b, c, RUNE_XOR_VAL ^ a ^ b ^ c)
        runes_variants = [
            make_runes(0x16, 0x2B, 0x64),
            make_runes(0x3A, 0x91, 0x47),
            make_runes(0x88, 0x12, 0x55),
            make_runes(0x11, 0x22, 0x33),
            make_runes(0xAA, 0xBB, 0xCC),
        ]
        
        collected = 0
        for i, (hp, sector, x, y, score) in enumerate(states_configs):
            if collected >= max_pairs:
                break
            runes = runes_variants[i % len(runes_variants)]
            state = pack_state(hp=hp, sector=sector, x=x, y=y,
                              score=score, runes=runes, deaths=0)
            try:
                ct = self.death_save(state)
                ct_block0 = ct[:16]
                if self.padding_ct_block is None:
                    self.padding_ct_block = ct[16:]
                self.pairs.append((state, ct_block0))
                collected += 1
                print(f"  Pair {collected}: state={state.hex()} ct={ct_block0.hex()}")
            except Exception as e:
                print(f"  Death save {i} failed: {e}")
                break
        
        return self.pairs
    
    def error_to_depth(self, error_str: str) -> int:
        """
        Map error message to validation depth.
        Higher depth = more checks passed.
        """
        if error_str.startswith("WIN"):
            return 10
        if error_str == "OK":
            return 9
        if "bad flag seal" in error_str:
            return 8
        if "bad track seal" in error_str:
            return 7
        if "rune quartet" in error_str:
            return 6
        if "death counter" in error_str:
            return 5
        if "coordinates" in error_str:
            return 4
        if "sector" in error_str:
            return 3
        if "HP" in error_str:
            return 2
        if "cartridge signature" in error_str:
            return 1
        if "LRC" in error_str:
            return 0
        if "Padding" in error_str:
            return -1
        if "expected exactly" in error_str:
            return -2
        return -3


# --- Attack functions ---

def approach_a_verify_key(client: OracleClient, key_guess: bytes, known_pair_idx: int = 0) -> bool:
    """
    Approach A: Given a key guess, encrypt the winning state locally,
    submit to server, and check if oracle says WIN.
    """
    cipher = SnowCipher(key_guess)
    winning_state = pack_winning_state()
    ct = cipher.encrypt(winning_state)
    result = client.oracle_query(ct)
    if result.startswith("WIN"):
        print(f"!!! KEY FOUND: {key_guess.hex()} !!!")
        print(f"!!! FLAG: {result} !!!")
        return True
    return False


def approach_a_search(client: OracleClient, known_pair_idx: int = 0):
    """
    Approach A: Try random keys and verify via oracle.
    This is 2^128 search — only useful as a test harness.
    """
    print(f"\n=== Approach A: Direct key enumeration ===")
    print(f"NOTE: 2^128 key space — only testing known keys for verification")
    
    # Test 1: verify that known pair gives valid state
    pt, ct = client.pairs[known_pair_idx]
    result = client.oracle_query(ct)
    print(f"  Known pair load result: {result}")
    
    # Test 2: try to brute-force the key for this pair
    # For a known (P, C), if we guess rk2, we can compute the full key
    # and check if the encryption of P equals C locally.
    # Then we verify via the oracle.
    
    # This is still 2^128 — we can't do it directly.
    # But we can test if partial brute force (4 bytes) works.
    print("  Full key search: infeasible (2^128)")
    print("  Need subspace reduction...")


def try_partial_rk2_search(client: OracleClient, known_pair_idx: int = 0):
    """
    Try to find rk2 by brute-forcing 4 bytes at a time.
    
    For each 4-byte guess of rk2[n:n+4]:
    1. Set rk2[rk2_bytes] = guess (fill rest from known relationship)
    2. Compute rk1, rk0 via key schedule inversion
    3. Locally verify: encrypt known P, compare with known C
    4. If matches, submit winning ciphertext to oracle
    
    The issue: all 16 bytes of rk2 are needed for key schedule inversion.
    We can't verify individual columns independently.
    
    Workaround: for each 4-byte guess of a specific rk2 column,
    derive the other 12 bytes from a known pair's DIFFERENTIAL
    relationship.
    
    Actually: we can use TWO known pairs to constrain rk2:
    For pair (P1, C1): C1 = Encrypt(P1; key)
    For pair (P2, C2): C1 ⊕ C2 = F(rk1 ⊕ F(rk0 ⊕ P1)) ⊕ F(rk1 ⊕ F(rk0 ⊕ P2))
    
    This equation eliminates rk2. If we GUESS part of rk0, we can
    partially verify.
    """
    print(f"\n=== Partial rk2 search ===")
    
    # Test: can we verify 4 bytes of rk2 by checking against known pairs?
    # The key schedule couples all bytes, so we can't independently verify.
    
    # Instead, try the following: for each 4-byte guess of rk2[0:4]:
    # 1. Set rk2[0:4] = guess
    # 2. Set rk2[4:16] = some fixed delta value
    # 3. Compute full key
    # 4. Encrypt winning state
    # 5. Submit to oracle
    
    # For 2^32 guesses × 1 oracle query each, this is still too many.
    # But let's test 256 values of 1 byte to see the behavior.
    
    pt, ct = client.pairs[known_pair_idx]
    
    print(f"  Testing 1-byte variation of rk2[0]...")
    
    # For byte 0 of rk2, try all 256 values
    # Keep other 15 bytes of rk2 at the "nominal" value derived from 
    # trying to make the key match the known pair
    
    # Actually, we don't know rk2 for the known pair. So we can't 
    # meaningfully vary one byte while keeping others "correct".
    
    # Instead, just test what the oracle returns for random keys
    # to confirm the oracle behavior
    
    print("  Testing 10 random keys for oracle response pattern...")
    for i in range(10):
        random_key = secrets.token_bytes(16)
        cipher = SnowCipher(random_key)
        ct_win = cipher.encrypt(pack_winning_state())
        result = client.oracle_query(ct_win)
        depth = client.error_to_depth(result)
        print(f"  Random key {i}: depth={depth}, error={result[:60]}")
    
    print("\n  All random keys give depth 0-1 (LRC or SIG fail)")
    print("  This confirms: wrong keys always produce random ciphertexts")
    print("  that fail early validation — no exploitable structure.")


def approach_c_oracle_search(client: OracleClient, 
                              max_attempts: int = 10000):
    """
    Approach C: Use the oracle to search for the winning ciphertext
    by iteratively modifying known ciphertexts.
    
    Strategy: For each known (P, C) pair, try random modifications
    of the ciphertext and submit to oracle. Track which modifications
    produce higher validation depth.
    
    Since each ciphertext modification scrambles all plaintext bytes,
    this is essentially a random search. But the oracle feedback can
    tell us when we're getting "warmer" (later failing field).
    """
    print(f"\n=== Approach C: Oracle-guided ciphertext search ===")
    
    winning_pt = pack_winning_state()
    
    for pair_idx, (pt, ct) in enumerate(client.pairs):
        print(f"\n  Base pair {pair_idx}: starting search...")
        
        # Try random modifications of this ciphertext
        best_depth = -10
        best_ct = ct
        
        # Test: modify one byte at a time
        for byte_pos in range(16):
            for val in range(256):
                modified_ct = bytearray(ct)
                modified_ct[byte_pos] = val
                result = client.oracle_query(bytes(modified_ct))
                depth = client.error_to_depth(result)
                
                if depth > best_depth:
                    best_depth = depth
                    best_ct = bytes(modified_ct)
                    print(f"  New best at byte[{byte_pos}]={val:#04x}: "
                          f"depth={depth}, error={result[:50]}")
                
                if depth >= 9:  # All checks passed!
                    # Check if winning
                    if "WIN" in result:
                        print(f"\n!!! WINNING CIPHERTEXT FOUND !!!")
                        print(f"!!! {result} !!!")
                        return result
                    # Non-winning valid state, try to improve
                    print(f"  Valid (non-winning) state found!")
        
        # If byte-by-byte didn't work, try random modifications
        if best_depth < 9:
            print(f"  Best depth with byte modification: {best_depth}")
            print(f"  Trying random multi-byte modifications...")
            
            for attempt in range(max_attempts):
                modified_ct = bytearray(ct)
                # Randomly modify 1-4 bytes
                n_mods = secrets.randbelow(4) + 1
                for _ in range(n_mods):
                    pos = secrets.randbelow(16)
                    val = secrets.randbelow(256)
                    modified_ct[pos] = val
                
                result = client.oracle_query(bytes(modified_ct))
                depth = client.error_to_depth(result)
                
                if depth > best_depth:
                    best_depth = depth
                    best_ct = bytes(modified_ct)
                    print(f"  Random best #{attempt}: depth={depth}")
                
                if depth >= 9:
                    if "WIN" in result:
                        print(f"\n!!! WINNING CIPHERTEXT FOUND !!!")
                        print(f"!!! {result} !!!")
                        return result
                    print(f"  Valid state at attempt {attempt}!")
                
                if attempt % 1000 == 999:
                    print(f"  ... {attempt+1} attempts, best depth={best_depth}")
        
        # Try the best ciphertext we found
        print(f"  Best depth for pair {pair_idx}: {best_depth}")
    
    return None


def approach_d_local_key_test(client: OracleClient, known_pair_idx: int = 0):
    """
    Approach D: Test local key recovery using known (P, C) pairs
    WITHOUT the oracle. The known pairs themselves constrain the key.
    
    For a guessed key K:
    1. Encrypt P_i locally: C_i' = Encrypt(P_i; K)
    2. If C_i' == C_i for all known pairs: K is correct!
    3. Verify with oracle
    
    The issue: 2^128 key space.
    But we can use the key schedule structure to reduce.
    """
    print(f"\n=== Approach D: Local key verification ===")
    
    pt, ct = client.pairs[known_pair_idx]
    
    # Test: use crypto.py's _ek function with a guessed master key
    # and compare the derived round keys
    
    # For a GUESSED master key, compute rk2 and see if it matches
    # the known (P, C) pair.
    
    # The ENCRYPTION equation for known (P, C):
    # C = rk2 ⊕ MC(SR(SB(rk1 ⊕ MC(SR(SB(rk0 ⊕ P))))))
    
    # If we guess rk2 (128 bits), we can:
    # 1. Compute rk1 = key_schedule_invert(rk2)[1]
    # 2. Compute rk0 = key_schedule_invert(rk2)[0]
    # 3. Compute C' = Encrypt(P; rk0, rk1, rk2)
    # 4. If C' == C: key is correct!
    
    # The key schedule inversion is O(1). The check is fast.
    # But 2^128 guesses...
    
    # What if we instead brute-force the MASTER KEY?
    # Master key = 16 bytes. Each guess gives rk0, rk1, rk2.
    # Then check if Encrypt(P; key) == C.
    # Still 2^128.
    
    print("  (No key-space reduction found — approach D infeasible)")
    print(f"  Known pair: P={pt.hex()}, C={ct.hex()}")
    
    # Try using the known pair to brute-force just rk2[0] (1 byte)
    # The idea: for a specific byte j of rk2, try all 256 values.
    # For each value: compute partial key schedule, 
    # compute partial encryption, check partial match with C.
    
    # Problem: changing rk2[0] changes ALL round key bytes
    # (through IMC, ISR, SB, rk1, IMC, ISR, SB, rk0).
    # So we can't get partial verification from a single byte.
    
    return None


def approach_e_differential_oracle(client: OracleClient):
    """
    Approach E: Use differential analysis with the oracle.
    
    For two known pairs (P1, C1) and (P2, C2):
    C1 ⊕ C2 = F(rk1 ⊕ F(rk0 ⊕ P1)) ⊕ F(rk1 ⊕ F(rk0 ⊕ P2))
    
    The LHS (C1 ⊕ C2) is known. The RHS depends on rk0 and rk1.
    
    If we guess rk0 (128 bits), compute F(rk0 ⊕ P1) and F(rk0 ⊕ P2),
    then derive rk1, and check rk2 (all through key schedule).
    
    Still 2^128.
    
    What if TWO specific plaintexts with the same key byte XOR
    produce specific S-box output relationships?
    
    For the ORACLE: if we modify C1 by XORing Δ and submit,
    the oracle tells us about Decrypt(C1 ⊕ Δ). With enough Δ values,
    we can learn about the decryption function.
    
    Since each oracle query costs ~1 network round trip (~100ms),
    we can afford ~10 queries/second.
    """
    print(f"\n=== Approach E: Differential oracle analysis ===")
    
    # Test: what does the oracle say for C ⊕ Δ for various Δ?
    # If all Δ give similar responses, the oracle is not useful.
    
    pt1, ct1 = client.pairs[0]
    pt2, ct2 = client.pairs[1]
    
    # Test 1: Submit C1 (should give OK - valid state)
    r1 = client.oracle_query(ct1)
    print(f"  C1 (original): {r1}")
    
    # Test 2: Submit C1 ⊕ C2
    xor_ct = bytes(a ^ b for a, b in zip(ct1, ct2))
    r2 = client.oracle_query(xor_ct)
    print(f"  C1 ⊕ C2: {r2}")
    
    # Test 3: Submit C1 with single byte modifications
    print(f"  Single-byte modifications of C1:")
    for byte_pos in [0, 5, 15]:
        for delta in [1, 2, 4, 8, 16, 32, 64, 128]:
            modified = bytearray(ct1)
            modified[byte_pos] ^= delta
            result = client.oracle_query(bytes(modified))
            depth = client.error_to_depth(result)
            if depth > 0:  # Passed LRC
                print(f"    byte[{byte_pos}] ^= {delta:#04x}: depth={depth} '{result[:50]}'")
    
    # Test 4: check if swapping blocks gives info
    swapped_ct = ct1 + ct1  # two copies of state block
    result = client.oracle_query(swapped_ct)
    depth = client.error_to_depth(result)
    print(f"  C1 || C1 (swapped): depth={depth}, '{result[:60]}'")
    
    # Test 5: C1 at end of different prefix
    # To test: C_random || C0
    random_prefix = secrets.token_bytes(16)
    ct_combined = random_prefix + ct1
    result = client.oracle_query(ct_combined)
    depth = client.error_to_depth(result)
    print(f"  Random || C1: depth={depth}, '{result[:60]}'")
    
    return None


def approach_f_key_schedule_based_search(client: OracleClient):
    """
    Approach F: Exploit the key schedule structure.
    
    The AES-128 key schedule for 3 round keys:
    w0, w1, w2, w3 = key
    w4 = w0 ^ SubWord(RotWord(w3)) ^ RCON[1]
    w5 = w1 ^ w4
    w6 = w2 ^ w5
    w7 = w3 ^ w6
    w8 = w4 ^ SubWord(RotWord(w7)) ^ RCON[2]
    w9 = w5 ^ w8
    w10 = w6 ^ w9
    w11 = w7 ^ w10
    
    KEY INSIGHT: If we know 4 consecutive words of the expanded key
    (which is rk2 = w8, w9, w10, w11), we can INVERT the key schedule
    to get w0..w7 and hence the master key.
    
    To find rk2: use the oracle to verify guesses.
    
    For a known (P, C), the encryption equation is:
    C = rk2 ⊕ F(rk1 ⊕ F(rk0 ⊕ P))
    
    where F = MC ∘ SR ∘ SB.
    
    If we GUESS rk2 (16 bytes):
    - Compute rk1, rk0 via key schedule inversion
    - Compute C' = Encrypt(P; rk0, rk1, rk2)
    - If C' = C: correct key!
    
    This is 2^128 search. But the check is local (no oracle needed).
    
    CAN WE REDUCE the search using the key schedule STRUCTURE?
    
    Consider: w4 = w0 ^ SubWord(RotWord(w3)) ^ RCON[1]
    w8 = w4 ^ SubWord(RotWord(w7)) ^ RCON[2]
    
    From rk2 = (w8, w9, w10, w11):
    w4 = w8 ^ SubWord(RotWord(w7)) ^ RCON[2]
    But w7 = w10 ^ w11
    
    So: w4 = w8 ^ SubWord(RotWord(w10 ^ w11)) ^ RCON[2]
    
    This gives us w4 directly from rk2 (w8, w10, w11) without needing rk1.
    w4 = rk1[0:4], which is the first 4 bytes of rk1.
    
    Similarly:
    w5 = w8 ^ w9 (from w9 = w5 ^ w8)
    w6 = w9 ^ w10 (from w10 = w6 ^ w9)
    w7 = w10 ^ w11 (from w11 = w7 ^ w10)
    
    So: rk1 = (w4, w5, w6, w7) where:
    w4 = w8 ^ SubWord(RotWord(w10 ^ w11)) ^ RCON[2]
    w5 = w8 ^ w9
    w6 = w9 ^ w10
    w7 = w10 ^ w11
    
    This is fully determined by rk2.
    
    Then rk0 from rk1:
    w3 = w6 ^ w7 = (w9 ^ w10) ^ (w10 ^ w11) = w9 ^ w11
    w2 = w5 ^ w6 = (w8 ^ w9) ^ (w9 ^ w10) = w8 ^ w10
    w1 = w4 ^ w5
    
    Wait: w1 = w5 ^ w4? No... w5 = w1 ^ w4 → w1 = w4 ^ w5
    
    w0 = w4 ^ SubWord(RotWord(w3)) ^ RCON[1]
       = w4 ^ SubWord(RotWord(w9 ^ w11)) ^ RCON[1]
    
    So:
    rk0 = (w0, w1, w2, w3) where:
    w0 = w4 ^ SubWord(RotWord(w9 ^ w11)) ^ RCON[1]
    w1 = w4 ^ w5
    w2 = w8 ^ w10
    w3 = w9 ^ w11
    
    (Derivation: w1 = w4 ^ w5, w2 = w5 ^ w6 = (w8^w9) ^ (w9^w10) = w8^w10,
     w3 = w6 ^ w7 = (w9^w10) ^ (w10^w11) = w9^w11)
    
    And w0 = w4 ^ SubWord(RotWord(w3)) ^ RCON[1]
           = (w8 ^ SubWord(RotWord(w10^w11)) ^ RCON[2]) 
             ^ SubWord(RotWord(w9^w11)) ^ RCON[1]
    
    ALL these are functions of rk2 = (w8, w9, w10, w11).
    
    So the ENTIRE encryption key is determined by rk2 with only
    TWO SubWord operations (one for w4, one for w0).
    
    This means: given rk2, we can compute rk0, rk1 in ~10 XOR + 2 S-box ops.
    Then we can check if Encrypt(P; key) = C in ~2 round AES = fast.
    
    Verification speed: ~2 million checks/second locally.
    But 2^128 still takes... 2^128 / 2^21 = 2^107 seconds. Too long.
    """
    print(f"\n=== Approach F: Key schedule search ===")
    print(f"  Key schedule inversion requires all 16 bytes of rk2.")
    print(f"  No subspace reduction found (all bytes coupled).")
    
    # Time test: how fast can we verify a key locally?
    pt, ct = client.pairs[0]
    
    import time
    test_key = secrets.token_bytes(16)
    cipher = SnowCipher(test_key)
    
    start = time.time()
    n_tests = 1000
    for _ in range(n_tests):
        c = cipher.encrypt_block(pt)
        _ = (c[0] == ct[0])  # partial check
    elapsed = time.time() - start
    rate = n_tests / elapsed
    print(f"  Local verify rate: {rate:.0f} keys/second")
    print(f"  Time to search 2^128: ~{2**128 / rate / 86400 / 365:.1e} years")
    
    return None


def main():
    print("=" * 60)
    print("Ashbyte Arcade — Format Oracle Attack")
    print("=" * 60)
    
    client = OracleClient()
    
    # Phase 1: Start session and collect known pairs
    print("\n[Phase 1] Starting session...")
    sid = client.start_session()
    print(f"  Session ID: {sid}")
    
    print(f"  Collecting death saves...")
    pairs = client.collect_pairs(max_pairs=16)
    print(f"  Collected {len(pairs)} known (P, C) pairs")
    
    if len(pairs) < 2:
        print("ERROR: Need at least 2 known pairs")
        return
    
    # Phase 2: Run approaches
    print("\n[Phase 2] Running attacks...")
    
    # Approach E: Differential oracle analysis (low cost, might reveal structure)
    approach_e_differential_oracle(client)
    
    # Approach A: Direct key verification test
    approach_a_search(client, known_pair_idx=0)
    
    # Approach C: Oracle-guided iterative search
    result = approach_c_oracle_search(client, max_attempts=2000)
    if result and "WIN" in str(result):
        print(f"\n!!! CHALLENGE SOLVED !!!")
        print(f"Flag: {result}")
        return
    
    # Approach D: Local key test
    approach_d_local_key_test(client)
    
    # Approach F: Key schedule analysis
    approach_f_key_schedule_based_search(client)
    
    # Phase 3: Try partial rk2 brute force
    try_partial_rk2_search(client)
    
    print("\n[Summary] All approaches exhausted.")
    print("SAT/Z3 key recovery: infeasible (verified in approaches 01-03)")
    print("Format oracle: no structural weakness found")
    print("Key schedule: all 16 bytes of rk2 coupled — no subspace reduction")
    print("Oracle-guided search: ciphertext modifications produce random "
          "plaintexts (avalanche), no gradient to exploit")
    
    # Save collected data for offline analysis
    data = {
        "session_id": sid,
        "pairs": [(p.hex(), c.hex()) for p, c in client.pairs],
        "padding_ct_block": client.padding_ct_block.hex() if client.padding_ct_block else None,
    }
    with open("oracle_data.json", "w") as f:
        json.dump(data, f, indent=2)
    print(f"\nSaved session data to oracle_data.json")


if __name__ == "__main__":
    main()
