import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words = list(struct.unpack(f"<{len(raw)//4}i", raw))

for i, w in enumerate(words):
    if w != 0:
        print(f"Index {i:4d} (0x{i*4:04x}): {w:10d} (0x{w & 0xffffffff:08x})")
