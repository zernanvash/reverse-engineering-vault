import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
bmp = words16[264:264 + 80*40]

print("--- 80x40 Bitmap from final dump ---")
for y in range(40):
    row = ""
    for x in range(80):
        val = bmp[y * 80 + x]
        row += "#" if val != 0 else "."
    print(row)

