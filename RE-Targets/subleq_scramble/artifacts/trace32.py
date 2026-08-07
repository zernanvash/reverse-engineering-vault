import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words = list(struct.unpack(f"<{len(raw)//4}i", raw))

# Trace execution word by word in 32-bit array
mem = list(words) + [0] * (1000000)

pc = 0
steps = 0

print("--- 32-bit execution trace ---")
while pc >= 0 and pc + 2 < len(mem) and steps < 50:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if 0 <= a < len(mem) else None
    val_b = mem[b] if 0 <= b < len(mem) else None
    print(f"Step {steps:2d} | PC {pc:6d} | mem[{a}] ({val_a}) -> mem[{b}] ({val_b}) | jmp {c}")
    if a < 0 or b < 0 or a >= len(mem) or b >= len(mem):
        print("Out of bounds halt")
        break
    mem[b] -= mem[a]
    if mem[b] <= 0:
        pc = c
    else:
        pc += 3
    steps += 1
