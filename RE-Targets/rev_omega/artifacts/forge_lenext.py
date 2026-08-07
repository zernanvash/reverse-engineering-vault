#!/usr/bin/env python3
"""
forge_lenext.py — SHA-256 length-extension forger for rev_omega (l3akCTF).

Authenticator confirmed from the binary:  tag = SHA-256(secret || body)
where body = job[0x30:]. Plain SHA-256, no HMAC/key padding => length
extension applies.  Given the original tag T and candidate secret length L:

  pad1  = canonical SHA-256 padding for a (L+len(body))-byte message
  body' = body || pad1 || payload
  tag'  = SHA256_continue(initial_state = T words, payload, total_len =
          (L + len(body) + len(pad1) + len(payload)) bytes)

The verifier hashes secret||body' and compares with tag' — matches because
SHA-256 state after hashing secret||body||pad1 is exactly T.

Pure-Python SHA-256 with settable initial state (hashlib can't do this).
K constants verified against the verifier PRX K table at vaddr 0x401000.
"""
import hashlib
import struct

K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1,
    0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
    0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786,
    0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147,
    0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
    0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b,
    0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a,
    0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
    0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
]
MASK = 0xffffffff


def rotr(x, n):
    return ((x >> n) | (x << (32 - n))) & MASK


def sha256_compress(state, block):
    """state: list of 8 u32; block: 64 bytes. Returns new state."""
    w = list(struct.unpack(">16I", block))
    for i in range(16, 64):
        s0 = rotr(w[i-15], 7) ^ rotr(w[i-15], 18) ^ (w[i-15] >> 3)
        s1 = rotr(w[i-2], 17) ^ rotr(w[i-2], 19) ^ (w[i-2] >> 10)
        w.append((w[i-16] + s0 + w[i-7] + s1) & MASK)
    a, b, c, d, e, f, g, h = state
    for i in range(64):
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = (h + S1 + ch + K[i] + w[i]) & MASK
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & MASK
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & MASK, c, b, a, (t1 + t2) & MASK
    return [(x + y) & MASK for x, y in zip(state, [a, b, c, d, e, f, g, h])]


def sha256_padding(msg_len):
    """Canonical SHA-256 padding for a msg_len-byte message (returns pad bytes)."""
    bit_len = msg_len * 8
    pad = b"\x80"
    pad += b"\x00" * ((56 - (msg_len + 1) % 64) % 64)
    pad += bit_len.to_bytes(8, "big")
    return pad


def sha256_continue(state_words, data, total_len):
    """SHA-256 with initial state = state_words, hashing `data`, final padding
    computed for a message of total_len bytes (the full extended message)."""
    st = list(state_words)
    padded = data + sha256_padding(total_len)
    for off in range(0, len(padded), 64):
        st = sha256_compress(st, padded[off:off + 64])
    return b"".join(x.to_bytes(4, "big") for x in st)


def length_extend(tag, orig_len, payload):
    """tag: 32-byte digest of secret||body; orig_len = len(secret)+len(body);
    payload: bytes appended after the canonical padding. Returns new tag."""
    state = list(struct.unpack(">8I", tag))
    pad1 = sha256_padding(orig_len)
    total = orig_len + len(pad1) + len(payload)
    return sha256_continue(state, payload, total), pad1


def forge(sample_path, L, payload, out_path, tag_override=None):
    """Build extended PRX: header preserved (entry/tag replaced), body extended."""
    f = open(sample_path, "rb").read()
    assert f[:4] == b"PRX\0"
    body = f[0x30:]
    tag = f[0x10:0x30] if tag_override is None else tag_override
    new_tag, pad1 = length_extend(tag, L + len(body), payload)
    body_ext = body + pad1 + payload
    header = bytearray(f[:0x30])
    header[0x10:0x30] = new_tag
    out = bytes(header) + body_ext
    open(out_path, "wb").write(out)
    return {
        "L": L, "orig_body_len": len(body), "pad1_len": len(pad1),
        "payload_len": len(payload), "new_tag": new_tag.hex(),
        "entry": None,  # set by caller
        "out_size": len(out),
        "orig_tag": tag.hex(),
    }


if __name__ == "__main__":
    # self-test with local secret
    SECRET = bytes.fromhex("00112233445566778899aabbccddeeff")
    body = b"some test body bytes" * 3
    tag = hashlib.sha256(SECRET + body).digest()
    payload = b"PAYLOAD"
    new_tag, pad1 = length_extend(tag, len(SECRET) + len(body), payload)
    real = hashlib.sha256(SECRET + body + pad1 + payload).digest()
    print("length_extend == real sha256:", new_tag == real)
    assert new_tag == real
    print("self-test OK")
