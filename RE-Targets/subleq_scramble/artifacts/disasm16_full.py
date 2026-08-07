import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}h", raw)

print(f"Total 16-bit words: {len(words16)}")

pc = 0
visited = set()
lines = []

while pc >= 0 and pc + 2 < len(words16):
    lines.append((pc, words16[pc], words16[pc+1], words16[pc+2]))
    if pc in visited:
        print(f"Loop detected at pc={pc}")
        break
    visited.add(pc)
    # Just print sequential disassembly for all valid range
    pc += 3
    if pc >= 200: break

for p, a, b, c in lines:
    print(f"PC {p:4d} (0x{p*2:03x}): subleq mem[{a:5d}], mem[{b:5d}], jmp {c:5d}")
