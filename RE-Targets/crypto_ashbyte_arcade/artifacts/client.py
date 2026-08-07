"""
Remote client for crypto_ashbyte_arcade.
Collects known (P,C) pairs from the death save oracle.
"""
import requests
import struct

BASE_URL = "http://154.57.164.75:30540"


def pack_state(hp=5, sector=1, x=2, y=2, score=0,
               runes=(0x16, 0x2B, 0x64, 0xFE), deaths=0):
    """Pack a game state into 16 bytes (as per app.py)."""
    st = bytearray(16)
    st[0] = 0x4E  # SIG
    st[1] = hp & 0xFF
    st[2] = sector & 0xFF
    st[3] = x & 0xFF
    st[4] = y & 0xFF
    st[5] = score & 0xFF
    st[6] = (score >> 8) & 0xFF
    st[7] = (score >> 16) & 0xFF
    st[8:12] = bytes(b & 0xFF for b in runes)
    # track_seal = (sector * 19 + x * 7 + y * 13 + score_lo) & 0xFF
    st[12] = (sector * 19 + x * 7 + y * 13 + st[5]) & 0xFF
    st[13] = deaths & 0xFF
    # flags_seal = (hp + sector + x + y + track) & 0xFF
    st[14] = (hp + sector + x + y + st[12]) & 0xFF
    # LRC = XOR of bytes 0-14
    lrc = 0
    for b in st[:15]:
        lrc ^= b
    st[15] = lrc
    return bytes(st)


def winning_state():
    """Winning state as per app.py."""
    return pack_state(
        hp=5, sector=9, x=18, y=13, score=10_000_000,
        runes=(0xC3, 0x7A, 0xB0, 0xAE), deaths=0
    )


def start_session():
    """Start a new session. Returns session_id string."""
    r = requests.post(f"{BASE_URL}/api/start", json={}, timeout=10)
    data = r.json()
    if not data.get("ok"):
        raise Exception(f"Failed to start session: {data}")
    return data["session_id"]


def death_save(session_id, state_bytes):
    """
    Send a death save.
    Returns (ciphertext_bytes, response_dict).
    """
    r = requests.post(f"{BASE_URL}/api/death", json={
        "session_id": session_id,
        "state_hex": state_bytes.hex()
    }, timeout=10)
    data = r.json()
    if not data.get("ok"):
        raise Exception(f"Death save failed: {data}")
    ct = bytes.fromhex(data["ciphertext"])
    return ct, data


def load_save(session_id, ciphertext_bytes):
    """Load a save. Returns response dict."""
    r = requests.post(f"{BASE_URL}/api/load", json={
        "session_id": session_id,
        "ciphertext": ciphertext_bytes.hex()
    }, timeout=10)
    return r.json()


def collect_pairs(session_id=None):
    """
    Collect (P,C) pairs from a session.
    Returns (session_id, pairs, padding_ct_block).
    """
    if session_id is None:
        session_id = start_session()

    pairs = []
    padding_ct_block = None

    # Generate 16 different valid states (non-winning)
    states_configs = [
        # (hp, sector, x, y, score)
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

    runes_variants = [
        (0x16, 0x2B, 0x64, 0xFE),
        (0x3A, 0x91, 0x47, 0x2D),
        (0x88, 0x12, 0x55, 0x76),
    ]

    for i, (hp, sector, x, y, score) in enumerate(states_configs):
        runes = runes_variants[i % len(runes_variants)]
        state = pack_state(hp=hp, sector=sector, x=x, y=y,
                          score=score, runes=runes, deaths=0)
        ct, _ = death_save(session_id, state)
        ct_block0 = ct[:16]
        if padding_ct_block is None:
            padding_ct_block = ct[16:]

        pairs.append((state, ct_block0))

    return session_id, pairs, padding_ct_block
