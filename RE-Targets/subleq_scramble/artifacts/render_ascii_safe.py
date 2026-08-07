import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
bmp = words16[264:]

print(f"Total bitmap u16 words available: {len(bmp)}")
width = 80
height = len(bmp) // width
print(f"Rendering {width} x {height}...")

for y in range(height):
    row = ""
    for x in range(width):
        val = bmp[y * width + x]
        row += "#" if val != 0 else " "
    print(row)

