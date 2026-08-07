import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)

# 1. Load final memory image
mem_final = list(words16) + [0] * (65536 - len(words16))

# 2. Forward trace to record step-by-step memory modifications / state transitions
# Initial state of memory for forward trace
mem = list(mem_final)
pc = 3
steps = 0

# We track all writes to memory locations >= 264
# Record tuple: (step, target_addr, val_before, val_after)
write_history = []

while pc < len(mem) and pc != 65535:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    if b >= 264:
        write_history.append((steps, b, val_b, new_b_u))
        
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
    else:
        pc += 3
        
    steps += 1

print(f"Forward trace finished after {steps} steps. Recorded {len(write_history)} bitmap writes.")

# 3. Rewind memory state from final dump back to step 0
mem_unscrambled = list(mem_final)

for step, addr, val_before, val_after in reversed(write_history):
    mem_unscrambled[addr] = val_before

# 4. Extract unscrambled bitmap at 264..264+80*40
bmp_orig = mem_unscrambled[264:264 + 80*40]

print("\n================ UNSCRAMBLED BITMAP (80x40) ================\n")
for y in range(40):
    row = ""
    for x in range(80):
        val = bmp_orig[y * 80 + x]
        row += "#" if val != 0 else " "
    print(row)
print("\n============================================================\n")

