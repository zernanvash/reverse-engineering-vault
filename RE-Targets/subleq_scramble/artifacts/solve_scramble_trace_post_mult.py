import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0

print("Trace iteration 1 after multiplication loop (step >= 256):")
while pc < len(mem) and pc != 65535 and steps < 290:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    if steps >= 256:
        print(f"Step {steps:3d} | PC {pc:4d} (0x{pc*2:04x}) | mem[{a:5d}]({val_a:5d}) -> mem[{b:5d}]({val_b:5d}) => {new_b_u:5d} ({new_b_s:6d}) | jmp {c:5d}", end="")
    
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
        if steps >= 256: print(f" -> jmp {c}")
    else:
        pc += 3
        if steps >= 256: print(f" -> next {pc}")
        
    steps += 1

