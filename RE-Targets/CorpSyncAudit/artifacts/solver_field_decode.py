#!/usr/bin/env python3
"""CorpSyncAudit solver — decodes 99-record anomalous log into shellcode with flag."""
import struct, re, sys
from pefile import PE

def main():
    # --- Load hash table from .rdata ---
    pe = PE('RE-Targets/CorpSyncAudit/artifacts/rev_CorpSyncAudit/CorpSyncAudit.exe')
    hash_table = list(struct.unpack_from('<32Q', pe.get_data(0x14001d680 - 0x140000000, 256), 0))

    FNV_BASE, FNV_PRIME = 0xcbf29ce484222325, 0x100000001b3
    def rot64_right(v, b):
        b &= 0x3f; return ((v >> b) | (v << (64 - b))) & 0xffffffffffffffff
    def fnv_hash(s):
        h = FNV_BASE
        for c in s.encode('ascii'):
            b = c
            if 0x60 < b < 0x7b: b -= 0x20
            h = (h ^ b) & 0xffffffffffffffff
            h = (h * FNV_PRIME) & 0xffffffffffffffff
            h = rot64_right(h, 13)
        c1, c2 = 0xff51afd7ed558ccd, 0xc4ceb9fe1a85ec53
        for r in range(3):
            h = (h ^ (h >> 33)) & 0xffffffffffffffff
            if r < 2: h = (h * (c1 if r == 0 else c2)) & 0xffffffffffffffff
        return h

    REGIONS = ['AFRICA_EAST','AFRICA_SOUTH','AFRICA_WEST','ASIA','EAST_ASIA',
               'EUROPE','EU_EASTERN','LATIN_AMERICA','NORTH_AMERICA','OCEANIA',
               'RUSSIA','SUB_SAHARAN_AFRICA','WORLD']
    region_to_idx = {r: j for r in REGIONS for h in [fnv_hash(r)]
                     for j, ht in enumerate(hash_table) if h == ht}
    weekday_xor = {'Monday':1,'Tuesday':2,'Wednesday':3,'Thursday':4,'Friday':5,'Saturday':6,'Sunday':7}

    # --- Parse log ---
    with open('RE-Targets/CorpSyncAudit/artifacts/rev_CorpSyncAudit/logs/sync_20260412_192364.log') as f:
        lines = f.read().strip().split('\n')

    raw_combined = bytearray()
    for i in range(2, len(lines), 2):
        m = re.match(r'(\w+), (\d+)/(\d+)/(\d+) (\d+):(\d+):(\d+) (\w+) (\w+) \| Region=(.+)', lines[i])
        if not (m and m.group(1) in weekday_xor): continue
        weekday, day, mon, year, h, m_, s, region_str = (
            m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)),
            int(m.group(5)), int(m.group(6)), int(m.group(7)), m.group(10))
        region_idx = region_to_idx.get(region_str, 0)
        bits = format(region_idx, '05b')
        l9 = weekday_xor[weekday]
        bc = [ord(c) for c in bits]
        l1c = h ^ 0xc if bc[0]==0x31 else h; l20 = m_ ^ 0x1e if bc[1]==0x31 else m_
        l24 = s ^ 0x1e if bc[2]==0x31 else s; l28 = day ^ 0x10 if bc[3]==0x31 else day
        u2 = mon ^ 6 if bc[4]==0x31 else mon
        v = (u2<<6)|(l1c<<27)|(l20<<21)|(l24<<15)|(l28<<10)|(year-1990)
        v &= 0xffffffff
        raw_combined.extend([((v>>24)&0xff)^l9, ((v>>16)&0xff)^l9, ((v>>8)&0xff)^l9, (v&0xff)^l9])

    # --- Compute accumulator ---
    acc = 0
    for i in range(0x4f672): acc = (acc + i) & 0xffffffff
    for i in range(0x2b157):
        if i == 0x2b44: acc ^= 0x424a
        acc = (acc + i) & 0xffffffff

    # --- Decode with IDTR=0x0ffd (tick=0) ---
    idtr = 0x0ffd
    fp = 0x27 ^ 2 ^ idtr ^ acc ^ 0
    fb = [(fp >> 24) & 0xff, (fp >> 16) & 0xff, (fp >> 8) & 0xff, fp & 0xff]
    decoded = bytearray(raw_combined[j] ^ fb[j % 4] for j in range(len(raw_combined)))

    # --- Extract flag from base64 in shellcode ---
    text = bytes(decoded)
    b64_hint = b'SFRC'  # base64-encoded "HTB{"
    pos = text.find(b64_hint)
    if pos < 0:
        print("ERROR: Base64 flag not found in decoded shellcode", file=sys.stderr)
        sys.exit(1)
    # Read until newline-terminated or non-base64 char
    import base64
    end = text.index(b'\n', pos) if b'\n' in text[pos:] else text.index(b' ', pos) if b' ' in text[pos:] else pos + 48
    b64 = text[pos:end].decode('ascii').rstrip('=')
    # Pad for proper base64 decode
    padding = 4 - (len(b64) % 4)
    if padding != 4: b64 += '=' * padding
    flag = base64.b64decode(b64).decode('ascii')

    print(f"Flag: {flag}")
    print(f"Hex fp: 0x{fp:08x}")
    print(f"Shellcode size: {len(decoded)} bytes")
    print(f"IDTR: 0x{idtr:04x}")
    print(f"Accumulator: 0x{acc:08x}")

    with open('RE-Targets/CorpSyncAudit/artifacts/flag.txt', 'w') as f:
        f.write(flag)

if __name__ == '__main__':
    main()
