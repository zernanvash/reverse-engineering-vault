import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0
iter_count = 0
path = []

while pc < len(mem) and pc != 65535:
    if pc == 6:
        iter_count += 1
        x = mem[258]
        y = mem[259]
        dx = mem[261]
        dy = mem[262]
        cnt = mem[260]
        path.append((iter_count, steps, cnt, x, y, dx, dy))
        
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

print(f"Total loop iterations: {len(path)}")
print("First 20 steps of random walk (iter, step, cnt, x, y, step_x, step_y):")
for p in path[:20]:
    print(f"  Iter {p[0]:4d} | Step {p[1]:5d} | Cnt {p[2]:4d} | pos=({p[3]:2d}, {p[4]:2d}) | delta=({p[5]:3d}, {p[6]:3d})")

print("\nLast 10 steps of random walk:")
for p in path[-10:]:
    print(f"  Iter {p[0]:4d} | Step {p[1]:5d} | Cnt {p[2]:4d} | pos=({p[3]:2d}, {p[4]:2d}) | delta=({p[5]:3d}, {p[6]:3d})")

