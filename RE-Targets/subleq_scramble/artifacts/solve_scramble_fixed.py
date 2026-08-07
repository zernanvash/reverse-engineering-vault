import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem_final = list(words16) + [0] * (65536 - len(words16))

mem = list(mem_final)
pc = 3
steps = 0

addr_to_pixel = {264 + i: i for i in range(3200)}

moves_count = 0

while pc < len(mem) and pc != 65535:
    # We catch the point right before PC 90/96 when src_addr and dst_addr are calculated
    if pc == 90:
        # At PC 90, src_addr is in mem[90]
        # At PC 96, dst_addr is in mem[97]
        # But wait! Let's check when mem[90] and mem[97] are computed!
        pass
    
    # Let's inspect when PC 96 executes
    if pc == 96:
        src_addr = mem[90]
        dst_addr = mem[97]
        if src_addr != dst_addr:
            moves_count += 1
            p_src = addr_to_pixel[src_addr]
            p_dst = addr_to_pixel[dst_addr]
            addr_to_pixel[src_addr] = p_dst
            addr_to_pixel[dst_addr] = p_src
            print(f"Move {moves_count:2d} (Step {steps:5d}): src={src_addr} <-> dst={dst_addr}")
            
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

print(f"\nTotal moves executed: {moves_count}")

