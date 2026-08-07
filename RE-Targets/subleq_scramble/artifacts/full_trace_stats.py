import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

# Let's trace until halt (PC=65535 or out of bounds)
pc = 3
steps = 0

# Track modifications to mem[264:]
bitmap_mods = []

while pc < len(mem) and pc != 65535:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    if b >= 264:
        bitmap_mods.append((steps, pc, a, b, val_a, val_b, new_b_u))
        
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
    else:
        pc += 3
        
    steps += 1
    if steps > 10000000: # 10M limit safety
        print("Reached step limit!")
        break

print(f"Total steps executed: {steps}")
print(f"Total modifications to bitmap area (>=264): {len(bitmap_mods)}")
if bitmap_mods:
    print("First 10 bitmap modifications:")
    for mod in bitmap_mods[:10]:
        print(f"  Step {mod[0]}: PC={mod[1]} mem[{mod[2]}]({mod[4]}) -> mem[{mod[3]}]({mod[5]}) = {mod[6]}")
