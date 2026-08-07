import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}h", raw)

# Trace execution word by word in 16-bit array
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3 # start at 3 since PC 0 was subleq 0 1 -1 (which halts)
steps = 0

print("--- 16-bit execution trace from PC=3 ---")
while pc >= 0 and pc + 2 < len(mem) and steps < 200:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if 0 <= a < len(mem) else None
    val_b = mem[b] if 0 <= b < len(mem) else None
    
    print(f"Step {steps:3d} | PC {pc:4d} | mem[{a:4d}] ({val_a:6d if val_a is not None else 0}) -> mem[{b:4d}] ({val_b:6d if val_b is not None else 0}) | jmp {c:4d}", end="")
    
    if a < 0 or b < 0 or a >= len(mem) or b >= len(mem):
        print(" -> OUT OF BOUNDS HALT")
        break
        
    mem[b] = (mem[b] - mem[a]) # 16-bit signed
    # Note: 16-bit integer overflow/wrap? Let's check signed 16-bit arithmetic
    if mem[b] < -32768: mem[b] += 65536
    if mem[b] > 32767: mem[b] -= 65536
    
    if mem[b] <= 0:
        pc = c
        print(f" -> branch to {c}")
    else:
        pc += 3
        print(f" -> next {pc}")
    steps += 1
