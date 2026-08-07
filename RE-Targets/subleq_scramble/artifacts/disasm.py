import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words = list(struct.unpack(f"<{len(raw)//4}i", raw))

for i in range(0, 96, 3):
    print(f"PC {i:3d}: subleq mem[{words[i]:3d}], mem[{words[i+1]:3d}], jmp {words[i+2]:3d}")
