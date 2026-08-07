import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0

print("--- 16-bit uint16 execution trace from PC=3 ---")
while pc < len(mem) and steps < 300:
    if pc == 65535 or pc + 2 >= len(mem):
        print(f"Halt requested or EOF at PC={pc}")
        break
        
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    # 16-bit signed evaluation for subtraction & condition check
    # unsigned subtraction mod 65536
    new_b_u = (val_b - val_a) & 0xffff
    # signed representation of new_b_u
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    print(f"Step {steps:3d} | PC {pc:4d} (0x{pc*2:04x}) | mem[{a:5d}]({val_a:5d}) -> mem[{b:5d}]({val_b:5d}) => {new_b_u:5d} ({new_b_s:6d}) | jmp {c:5d}", end="")
    
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
        print(f" -> branch {c}")
    else:
        pc += 3
        print(f" -> next {pc}")
        
    steps += 1

print(f"Finished after {steps} steps. Final PC={pc}")
