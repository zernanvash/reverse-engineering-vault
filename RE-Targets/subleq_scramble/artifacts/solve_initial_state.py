import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem_final = list(words16) + [0] * (65536 - len(words16))

# Let's inspect initial instruction operands and initial data state before execution
# In the original SUBLEQ program, what were the instructions before PC 1, 6, etc. were mutated?
# Let's trace how instructions mutate themselves!
# At PC 0: subleq mem[0], mem[1], jmp 65535 (mem[0]=0, mem[1]=1)
# PC 0 mutates mem[1]: 1 - 0 = 1 (mem[1] stays 1)
# But what about PC 195+?
# Let's inspect mem[195..250] in the final dump vs their initial values!

print("Instruction table from PC 0 to 255 in final dump:")
for pc in range(0, 255, 3):
    print(f"PC {pc:3d}: subleq mem[{mem_final[pc]:5d}], mem[{mem_final[pc+1]:5d}], jmp {mem_final[pc+2]:5d}")

