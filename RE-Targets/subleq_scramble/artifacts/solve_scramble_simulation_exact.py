import struct
from PIL import Image

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem_final = list(words16) + [0] * (65536 - len(words16))

# Let's trace forward execution starting from initial state
# Note: In the final dump, mem_final[264:264+3200] contains the final pixel values (0 or 1).
# During forward execution, the program moves pixel values between memory addresses!
# `curr_val[addr]` tracks the value of pixel at memory address `addr` (264 <= addr < 264+3200).
# Initially before forward execution, what is `curr_val`?
# In forward execution, when mem[cell] is modified (e.g. PC 96 increments cell by 2, PC 135 decrements src by 1, PC 135 decrements cell by 1),
# we can simulate the EXACT forward SUBLEQ operations on a symbolic/tracked array of pixel values!
# Alternatively, since the forward execution performs deterministic updates to mem[264..3463]:
# Let's track memory modifications precisely!

mem = list(mem_final)
pc = 3
steps = 0

# Record every modification to bitmap memory >= 264
# (step, addr, val_before, val_after)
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

print(f"Total steps: {steps}, Total bitmap modifications: {len(mods)}")

# Rewind memory state for bitmap cells [264..3463]
unscrambled_mem = list(words16)

for step, addr, val_before, val_after in reversed(mods):
    if addr < len(unscrambled_mem):
        unscrambled_mem[addr] = val_before

bmp_orig = unscrambled_mem[264:264 + 3200]

print(f"Non-zero count in original bitmap: {sum(1 for x in bmp_orig if x != 0)}")

# Save rendered image
img = Image.new("1", (80, 40))
for y in range(40):
    for x in range(80):
        pixel = 1 if bmp_orig[y * 80 + x] != 0 else 0
        img.putpixel((x, y), pixel)

img.save("/home/kaizo/reverse-engineering-vault/RE-Targets/subleq_scramble/artifacts/flag_unscrambled.png")
print("Saved /home/kaizo/reverse-engineering-vault/RE-Targets/subleq_scramble/artifacts/flag_unscrambled.png")

print("\n================ ASCII RENDER OF RECOVERED IMAGE ================\n")
for y in range(40):
    row = ""
    for x in range(80):
        row += "#" if bmp_orig[y * 80 + x] != 0 else " "
    print(row)
print("\n=================================================================\n")

