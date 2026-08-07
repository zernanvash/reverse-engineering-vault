import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

# Try as int16
words16 = struct.unpack(f"<{len(raw)//2}h", raw)

print(f"Total 16-bit words: {len(words16)}")
for i in range(0, min(120, len(words16)), 3):
    print(f"PC16 {i:3d}: subleq mem[{words16[i]:5d}], mem[{words16[i+1]:5d}], jmp {words16[i+2]:5d}")
