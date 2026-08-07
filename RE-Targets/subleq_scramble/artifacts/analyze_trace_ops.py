import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0
ops = []

while pc < len(mem) and pc != 65535:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    # Record when memory pointer is calculated or swapped
    if pc == 90:
        ops.append(('READ_SRC', mem[90]))
    elif pc == 96:
        ops.append(('WRITE_DST', mem[97], mem[mem[97]]))
    elif pc == 135:
        ops.append(('DECR_SRC', mem[90]))
    elif pc == 156:
        ops.append(('LOOP_END', mem[258], mem[259], mem[260]))
        
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
    else:
        pc += 3
        
    steps += 1

print(f"Total recorded loop operations: {len(ops)}")
for op in ops[:30]:
    print(op)

