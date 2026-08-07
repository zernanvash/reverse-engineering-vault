import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words = list(struct.unpack(f"<{len(raw)//4}i", raw))

for i in range(0, 96, 3):
    a, b, c = words[i], words[i+1], words[i+2]
    a0, a1 = a & 0xffff, (a >> 16) & 0xffff
    b0, b1 = b & 0xffff, (b >> 16) & 0xffff
    c0, c1 = c & 0xffff, (c >> 16) & 0xffff
    print(f"PC {i:2d} (word {i:2d}): [{a0:4d}, {b0:4d}, {c0:4d}]  High: [{a1:4d}, {b1:4d}, {c1:4d}]")
