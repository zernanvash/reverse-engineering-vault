import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words = list(struct.unpack(f"<{len(raw)//4}i", raw))

for i, w in enumerate(words):
    # Print elements that look like small numbers or valid pointers within 0..1728
    if 0 <= w < 1728 or -100 <= w < 0:
        if i > 96:
            print(f"Index {i:4d}: {w:6d}")
