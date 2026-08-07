import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem_final = list(words16) + [0] * (65536 - len(words16))

# Let's trace forward execution to record all 21 transfers (swaps)
mem = list(mem_final)
pc = 3
steps = 0

swaps = []

while pc < len(mem) and pc != 65535:
    if pc == 96:
        src_addr = mem[90]
        dst_addr = mem[97]
        if src_addr != dst_addr:
            swaps.append((src_addr, dst_addr))
            
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
    else:
        pc += 3
        
    steps += 1

print(f"Recorded {len(swaps)} swaps:")
for idx, (s, d) in enumerate(swaps):
    print(f"  Swap {idx+1:2d}: mem[{s}] <-> mem[{d}] (indices {s-264} <-> {d-264})")

# Let's apply these swaps in REVERSE order to the final bitmap memory state!
# mem_final[264:264+3200] is the final bitmap
bmp = list(words16[264:264 + 3200])

for s_addr, d_addr in reversed(swaps):
    s_idx = s_addr - 264
    d_idx = d_addr - 264
    bmp[s_idx], bmp[d_idx] = bmp[d_idx], bmp[s_idx]

print("\n================ UNSCRAMBLED ORIGINAL BITMAP AFTER REVERSE SWAPS ================\n")
for y in range(40):
    row = ""
    for x in range(80):
        val = bmp[y * 80 + x]
        row += "#" if val != 0 else " "
    print(row)
print("\n=================================================================================\n")

