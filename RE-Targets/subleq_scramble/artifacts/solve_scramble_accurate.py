import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem_final = list(words16) + [0] * (65536 - len(words16))

# Let's trace forward execution and track positions of bitmap elements!
# Initially, each memory address addr (264..264+3200) contains pixel orig_p_idx = addr - 264.
# `pos_of_pixel[orig_idx]` = current memory address of pixel `orig_idx`.
# `pixel_at_addr[addr]` = pixel `orig_idx` currently stored at `addr`.

pos_of_pixel = {i: 264 + i for i in range(3200)}
pixel_at_addr = {264 + i: i for i in range(3200)}

mem = list(mem_final)
pc = 3
steps = 0

transfers = 0

while pc < len(mem) and pc != 65535:
    # Right after PC 90 and PC 96 execute in an iteration,
    # let's detect when PC 96 executes!
    if pc == 96:
        # Check if PC 93 was taken or if bit transfer occurred
        # Wait, PC 93 is: subleq mem[2], mem[253], jmp 135
        # If branch was taken, PC went to 135 (skipping 96)!
        # If PC reached 96, it means mem[253] > 0 (so src pixel bit was 1)!
        src_addr = mem[90]
        dst_addr = mem[97]
        if src_addr != dst_addr:
            transfers += 1
            p_src = pixel_at_addr[src_addr]
            p_dst = pixel_at_addr[dst_addr]
            
            # Swap positions of p_src and p_dst!
            pixel_at_addr[src_addr] = p_dst
            pixel_at_addr[dst_addr] = p_src
            pos_of_pixel[p_src] = dst_addr
            pos_of_pixel[p_dst] = src_addr
            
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

print(f"Recorded {transfers} pixel swaps during forward execution.")

# Reconstruct original bitmap:
# `pixel_at_addr` at the end of simulation maps final memory address -> original pixel index!
# So for each address `addr` (264..264+3200):
# The value in `mem_final[addr]` is the final state of the pixel that originated at `pixel_at_addr[addr]`.
# Wait! Since pixels swapped places:
# Original pixel `orig_p` ended up at `pos_of_pixel[orig_p]`.
# So `orig_bitmap[orig_p] = mem_final[pos_of_pixel[orig_p]]`.

final_bmp = mem_final[264:264 + 3200]
orig_bmp = [0] * 3200

for orig_p in range(3200):
    final_addr = pos_of_pixel[orig_p]
    orig_bmp[orig_p] = mem_final[final_addr]

print("\n================ RECONSTRUCTED ORIGINAL BITMAP (80x40) ================\n")
for y in range(40):
    row = ""
    for x in range(80):
        val = orig_bmp[y * 80 + x]
        row += "#" if val != 0 else " "
    print(row)
print("\n=======================================================================\n")

