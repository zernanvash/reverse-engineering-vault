import struct
import copy

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem_final = list(words16) + [0] * (65536 - len(words16))

# Let's trace forward execution and track positions of bitmap elements!
# Initially, position map pos_at_addr[addr] = orig_index
# At step 0: bitmap cell at memory address `addr` (264 <= addr < 264+3200) contains pixel `orig_index = addr - 264`.
# When the program transfers a pixel from `src_addr` to `dst_addr`:
# If src_addr != dst_addr:
#   pixel at src_addr moves to dst_addr (or they swap positions).
# Let's trace pixel movements in the forward execution!

mem = list(mem_final)
pc = 3
steps = 0

# Track pixel locations: pixel_loc[orig_idx] = current_mem_addr
pixel_loc = {i: 264 + i for i in range(3200)}
# Inverse map: addr_to_pixel[mem_addr] = orig_pixel_idx
addr_to_pixel = {264 + i: i for i in range(3200)}

# Trace operations:
# At PC 96: dst_cell = mem[97]
# At PC 135: src_cell = mem[90]
# When a pixel bit (1) is moved from src_cell to dst_cell, or when values are updated:
# Let's see: at PC 96, mem[dst_cell] is incremented by 2 (from 0 to 2).
# At PC 135, mem[src_cell] is decremented by 1 (from 1 to 0).
# At PC 147/153, mem[dst_cell] is adjusted (from 2 to 1).
# So the pixel bit (1) at `src_cell` was moved to `dst_cell`!
# Therefore: in terms of the bitmap state, `src_cell` becomes 0, `dst_cell` becomes 1.
# If `src_cell` had pixel P_src and `dst_cell` had pixel P_dst (which was 0),
# then pixel P_src is now at `dst_cell`!

history_moves = []

while pc < len(mem) and pc != 65535:
    if pc == 96:
        src_addr = mem[90]
        dst_addr = mem[97]
        if src_addr != dst_addr:
            history_moves.append((steps, src_addr, dst_addr))
            # Update pixel tracking
            p_src = addr_to_pixel.get(src_addr)
            p_dst = addr_to_pixel.get(dst_addr)
            if p_src is not None and p_dst is not None:
                addr_to_pixel[src_addr] = p_dst
                addr_to_pixel[dst_addr] = p_src
                pixel_loc[p_src] = dst_addr
                pixel_loc[p_dst] = src_addr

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

print(f"Total pixel moves recorded: {len(history_moves)}")

# Now we have `addr_to_pixel`: for every memory address `addr` (264..264+3200),
# `addr_to_pixel[addr]` tells us which ORIGINAL pixel index ended up at `addr` in the final dump!
# So to reconstruct the ORIGINAL image:
# original_pixel[orig_idx] = final_dump_bitmap[addr_where_orig_idx_ended_up]

final_bmp = mem_final[264:264 + 3200]
orig_bmp = [0] * 3200

for addr in range(264, 264 + 3200):
    orig_p_idx = addr_to_pixel[addr]
    orig_bmp[orig_p_idx] = final_bmp[addr - 264]

print("\n================ RECONSTRUCTED ORIGINAL BITMAP (80x40) ================\n")
for y in range(40):
    row = ""
    for x in range(80):
        val = orig_bmp[y * 80 + x]
        row += "#" if val != 0 else " "
    print(row)
print("\n=======================================================================\n")

