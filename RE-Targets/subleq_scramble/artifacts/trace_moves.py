import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0
moves = []

curr_src = None
curr_dst = None

while pc < len(mem) and pc != 65535:
    if pc == 90:
        curr_src = mem[90]
    elif pc == 96:
        curr_dst = mem[97]
        # At PC 96, mem[254] (65534 = -2) subtracted from mem[curr_dst] (0) => 2
        moves.append((steps, curr_src, curr_dst))
        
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

print(f"Total moves recorded: {len(moves)}")
print("First 20 moves (step, src, dst):")
for m in moves[:20]:
    print(f"  Step {m[0]:5d}: src={m[1]} -> dst={m[2]}")

