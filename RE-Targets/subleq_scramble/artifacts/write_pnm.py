import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0
mods = []

while pc < len(mem) and pc != 65535:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    if b >= 264:
        mods.append((steps, b, val_b, new_b_u))
        
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
    else:
        pc += 3
        
    steps += 1

unscrambled_mem = list(words16)
for step, addr, val_before, val_after in reversed(mods):
    if addr < len(unscrambled_mem):
        unscrambled_mem[addr] = val_before

bmp_orig = unscrambled_mem[264:264 + 3200]

# Write PBM (Portable BitMap) format
pbm_path = "/home/kaizo/reverse-engineering-vault/RE-Targets/subleq_scramble/artifacts/flag_unscrambled.pbm"
with open(pbm_path, "w") as f:
    f.write("P1\n80 40\n")
    for y in range(40):
        row = " ".join("1" if bmp_orig[y * 80 + x] != 0 else "0" for x in range(80))
        f.write(row + "\n")

print(f"Saved PBM file to {pbm_path}")

# Write PGM (Portable GrayMap) format (scaled x4 for high clarity)
pgm_path = "/home/kaizo/reverse-engineering-vault/RE-Targets/subleq_scramble/artifacts/flag_unscrambled.pgm"
scale = 4
with open(pgm_path, "w") as f:
    f.write(f"P2\n{80*scale} {40*scale}\n255\n")
    for y in range(40):
        for sy in range(scale):
            row_pixels = []
            for x in range(80):
                val = "255" if bmp_orig[y * 80 + x] != 0 else "0"
                row_pixels.extend([val] * scale)
            f.write(" ".join(row_pixels) + "\n")

print(f"Saved PGM file to {pgm_path}")

