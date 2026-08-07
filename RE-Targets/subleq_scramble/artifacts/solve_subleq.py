import struct
from PIL import Image

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem_init = list(words16) + [0] * (65536 - len(words16))

# Step 1: Forward execution to record exact permutation mapping of memory cells >= 264
mem = list(mem_init)
pc = 3
steps = 0

# Track permutation of indices
# p_map[i] represents where the value at initial index i ends up at step N
p_map = list(range(len(mem)))

swaps = []

while pc < len(mem) and pc != 65535:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    # Record modification
    # Notice: when mem[b] is modified, if b >= 264, track it!
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
    else:
        pc += 3
        
    steps += 1

print(f"Simulation finished after {steps} steps.")

# Let's inspect mem[264:264+80*40] in the final dump vs bitmap rendering
final_bitmap = list(words16[264:264 + 80*40])
print(f"Final bitmap non-zero count: {sum(1 for x in final_bitmap if x != 0)}")

# Let's render final bitmap as image
img = Image.new("L", (80, 40))
for y in range(40):
    for x in range(80):
        val = final_bitmap[y * 80 + x]
        # pixel value 0 -> black (0), non-zero -> white (255)
        pixel = 255 if val != 0 else 0
        img.putpixel((x, y), pixel)

img.save("/home/kaizo/reverse-engineering-vault/RE-Targets/subleq_scramble/artifacts/final_dump_render.png")
print("Saved final_dump_render.png")
