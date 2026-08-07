import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0
iter_count = 0

print("Tracing outer loop iterations...")
while pc < len(mem) and pc != 65535:
    # At PC 165, it jumps back to PC 6 (start of main outer loop iteration)
    if pc == 6:
        iter_count += 1
        # Let's inspect state variables:
        # mem[258] = dx, mem[261] = step_x?
        # mem[259] = dy, mem[262] = step_y?
        # mem[260] = counter (starts 9999)
        # mem[263] = base ptr (264)
        # mem[90], mem[136], mem[97] are current calculated src/dst offsets
        print(f"Iter {iter_count:3d} (Step {steps:5d}): mem[258]={mem[258]}, mem[259]={mem[259]}, mem[260]={mem[260]} | src_offset=mem[90]={mem[90]}, dst_offset=mem[97]={mem[97]}")
        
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
    if iter_count >= 25: break

