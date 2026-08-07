import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words = list(struct.unpack(f"<{len(raw)//4}i", raw))

for i in range(0, 96, 3):
    a, b, c = words[i], words[i+1], words[i+2]
    # Unpack low 16 bits and high 16 bits (or check signed 16-bit)
    a_low, a_high = a & 0xffff, (a >> 16) & 0xffff
    b_low, b_high = b & 0xffff, (b >> 16) & 0xffff
    c_low, c_high = c & 0xffff, (c >> 16) & 0xffff
    if a_high > 32767: a_high -= 65536
    if b_high > 32767: b_high -= 65536
    if c_high > 32767: c_high -= 65536
    
    print(f"PC {i:2d} (0x{i*4:03x}): A=({a_low:3d}, {a_high:3d})  B=({b_low:3d}, {b_high:3d})  C=({c_low:3d}, {c_high:3d})")
