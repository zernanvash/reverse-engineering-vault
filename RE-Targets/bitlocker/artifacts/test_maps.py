def sm_crc32_2(data: bytes) -> int:
    val = 0x77fffdff
    for b in data:
        val ^= b
        for _ in range(8):
            lsb = val & 1
            val >>= 1
            if lsb:
                val ^= 0xf95d745e
    return (~val) & 0xffffffff

target_hash = 0x5507bdb7

with open('/proc/self/maps', 'r') as f:
    for line in f:
        line_str = line.strip()
        parts = line_str.split()
        if len(parts) >= 6:
            path = parts[5]
            if len(path) >= 8:
                sub = path[-8:].encode('ascii')
                h = sm_crc32_2(sub)
                print(f"Path: {path} | Sub: {sub} | Hash: {hex(h)}")
                if h == target_hash:
                    print(f"--> MATCH FOUND! {path} has base {parts[0].split('-')[0]}")
