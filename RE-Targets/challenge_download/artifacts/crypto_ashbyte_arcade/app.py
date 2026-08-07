import os
import secrets
from flask import Flask, jsonify, render_template, request

from crypto import SnowCipher, compute_lrc

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

STARTING_LIVES = 16

FIELD_NAMES = [
    "SIG",
    "HP",
    "SECTOR",
    "X",
    "Y",
    "SCORE_LO",
    "SCORE_MID",
    "SCORE_HI",
    "RUNE_A",
    "RUNE_B",
    "RUNE_C",
    "RUNE_D",
    "TRACK",
    "DEATHS",
    "FLAGS",
    "LRC",
]

SIG = 0x4E
RUNE_XOR = 0xA7
WIN_SCORE = 10_000_000
WIN_SECTOR = 9
WIN_X = 18
WIN_Y = 13
WIN_RUNES = (0xC3, 0x7A, 0xB0, 0xAE)  # XORs to RUNE_XOR.
DEFAULT_RUNES = (0x16, 0x2B, 0x64, 0xFE)  # Also XORs to RUNE_XOR.

SESSIONS = {}

class SaveError(ValueError):
    pass

def track_seal(sector, x, y, score_lo):
    return (sector * 19 + x * 7 + y * 13 + score_lo) & 0xFF

def flags_seal(hp, sector, x, y, track) -> int:
    return (hp + sector + x + y + track) & 0xFF

def pack_state(*, hp=5, sector=1, x=2, y=2, score=0, runes=DEFAULT_RUNES, deaths=0):
    if len(runes) != 4:
        raise ValueError("runes must contain four bytes")
    st = bytearray(16)
    st[0] = SIG
    st[1] = hp & 0xFF
    st[2] = sector & 0xFF
    st[3] = x & 0xFF
    st[4] = y & 0xFF
    st[5] = score & 0xFF
    st[6] = (score >> 8) & 0xFF
    st[7] = (score >> 16) & 0xFF
    st[8:12] = bytes(b & 0xFF for b in runes)
    st[12] = track_seal(st[2], st[3], st[4], st[5])
    st[13] = deaths & 0xFF
    st[14] = flags_seal(st[1], st[2], st[3], st[4], st[12])
    st[15] = compute_lrc(bytes(st[:15]))
    return bytes(st)

def default_state():
    return pack_state()

def winning_state():
    return pack_state(
        hp=5,
        sector=WIN_SECTOR,
        x=WIN_X,
        y=WIN_Y,
        score=WIN_SCORE,
        runes=WIN_RUNES,
        deaths=0,
    )

def score_from_state(st):
    return st[5] | (st[6] << 8) | (st[7] << 16)

def decode_state(st):
    rune_xor = st[8] ^ st[9] ^ st[10] ^ st[11] if len(st) == 16 else None
    return {
        "raw_hex": st.hex(),
        "fields": {FIELD_NAMES[i]: st[i] for i in range(min(16, len(st)))},
        "score": score_from_state(st) if len(st) == 16 else None,
        "lrc_ok": len(st) == 16 and st[15] == compute_lrc(st[:15]),
        "rune_xor": rune_xor,
        "rune_xor_ok": rune_xor == RUNE_XOR,
    }

def require_state_format(st):
    if len(st) != 16:
        raise SaveError("expected exactly 16 save RAM bytes")
    if st[15] != compute_lrc(st[:15]):
        raise SaveError("bad LRC checksum")
    if st[0] != SIG:
        raise SaveError("bad cartridge signature")
    if not (1 <= st[1] <= 9):
        raise SaveError("HP outside normal cartridge range")
    if not (1 <= st[2] <= 9):
        raise SaveError("sector outside mapped vault range")
    if not (1 <= st[3] <= 18 and 1 <= st[4] <= 13):
        raise SaveError("coordinates outside vault map")
    if st[13] > 31:
        raise SaveError("death counter overflow")
    if (st[8] ^ st[9] ^ st[10] ^ st[11]) != RUNE_XOR:
        raise SaveError("rune quartet is not balanced")
    expected_track = track_seal(st[2], st[3], st[4], st[5])
    if st[12] != expected_track:
        raise SaveError("bad track seal")
    expected_flags = flags_seal(st[1], st[2], st[3], st[4], st[12])
    if st[14] != expected_flags:
        raise SaveError("bad flag seal")

def is_winning_state(st):
    try:
        require_state_format(st)
    except SaveError:
        return False
    return (
        st[1] > 0
        and st[2] == WIN_SECTOR
        and st[3] == WIN_X
        and st[4] == WIN_Y
        and score_from_state(st) >= WIN_SCORE
        and tuple(st[8:12]) == WIN_RUNES
    )

def new_session():
    sid = secrets.token_hex(16)
    key = secrets.token_bytes(16)
    SESSIONS[sid] = {
        "key": key,
        "lives": STARTING_LIVES,
        "deaths": 0,
        "game_over": False,
        "death_saves": [],
    }
    return sid

def get_session_or_error(sid):
    if sid not in SESSIONS:
        raise SaveError("bad session")
    return SESSIONS[sid]

def budget_payload(sess):
    return {
        "lives_remaining": sess["lives"],
        "num_of_deaths": sess["deaths"],
        "game_over": sess["game_over"],
    }

def spend_life_for_death(sess):
    if sess.get("game_over") or sess.get("lives", 0) <= 0:
        raise SaveError("GAME OVER: no lives left, no more death saves")
    sess["lives"] -= 1
    sess["deaths"] += 1
    if sess["lives"] <= 0:
        sess["game_over"] = True

@app.get("/")
def index():
    return render_template("game.html")

@app.post("/api/start")
def api_start():
    sid = new_session()
    return jsonify({"ok": True, "session_id": sid, "lives": STARTING_LIVES})

@app.post("/api/death")
def api_death():
    data = request.get_json(silent=True) or {}
    sid = data.get("session_id", "")
    try:
        sess = get_session_or_error(sid)
        # A death consumes a life before the save hardware tries to serialize RAM.
        # Bad probes therefore waste a death-save slot, but there is no separate
        # manual save/export budget.
        spend_life_for_death(sess)
    except SaveError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 403

    try:
        st = bytes.fromhex(data.get("state_hex", data.get("state", "")))
        require_state_format(st)
    except Exception as exc:
        return jsonify({"ok": False, "error": f"death-save RAM rejected: {exc}", **budget_payload(sess)}), 400

    if is_winning_state(st):
        return jsonify(
            {
                "ok": False,
                "error": "the cartridge does not create death saves after the relic is already won",
                **budget_payload(sess),
            }
        ), 403

    cipher = SnowCipher(sess["key"])
    ct = cipher.encrypt(st)
    entry = {
        "death": sess["deaths"],
        "ciphertext": ct.hex(),
    }
    sess["death_saves"].append(entry)
    return jsonify({"ok": True, **entry, **budget_payload(sess)})

@app.post("/api/load")
def api_load():
    data = request.get_json(silent=True) or {}
    sid = data.get("session_id", "")
    try:
        sess = get_session_or_error(sid)
    except SaveError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 401

    try:
        blob = bytes.fromhex(data.get("ciphertext", data.get("save", "")))
    except ValueError:
        return jsonify({"ok": False, "error": "ciphertext must be hex"}), 400

    if len(blob) != 32:
        return jsonify({"ok": False, "error": "expected 32 ciphertext bytes: one save block plus PKCS#7 padding block"}), 400

    try:
        cipher = SnowCipher(sess["key"])
        st = cipher.decrypt(blob)
        require_state_format(st)
    except Exception as exc:
        return jsonify({"ok": False, "error": f"save rejected: {exc}"}), 400

    won = is_winning_state(st)
    response = {"ok": True, "win": won, "state": decode_state(st), **budget_payload(sess)}
    if won:
        response["flag"] = open("flag.txt", "rb").read().strip().decode()
        response["message"] = "Vault opened. The encrypted save reached the relic room. Here you are: "
    else:
        response["message"] = "Tape loaded, but the relic room is still sealed."
    return jsonify(response)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)