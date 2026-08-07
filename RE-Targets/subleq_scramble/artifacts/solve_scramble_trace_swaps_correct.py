import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0
iter_idx = 0

swaps = []

while pc < len(mem) and pc != 65535:
    if pc == 6:
        iter_idx += 1
        
    if pc == 96:
        src_addr = mem[90]
        dst_addr = mem[97]
        swaps.append((iter_idx, steps, src_addr, dst_addr))
        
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

print(f"Total swaps triggered at PC 96: {len(swaps)}")
for s in swaps[:10]:
    print(f"  Iter {s[0]:2d} | Step {s[1]:5d} | src_addr={s[2]} (idx {s[2]-264}) -> dst_addr={s[3]} (idx {s[3]-264})")

