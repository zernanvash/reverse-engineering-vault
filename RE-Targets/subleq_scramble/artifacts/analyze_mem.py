import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

u16 = list(struct.unpack(f"<{len(raw)//2}H", raw))

print("Header constants / state at index 250..265:")
for i in range(250, 265):
    print(f"  mem[{i:3d}] (0x{i*2:04x}): {u16[i]:5d} (0x{u16[i]:04x})")

print("\nInstruction operands at PC 36, 42, 48, 90, 96:")
print(f"  PC 36: subleq mem[{u16[36]}], mem[{u16[37]}], jmp {u16[38]}")
print(f"  PC 42: subleq mem[{u16[42]}], mem[{u16[43]}], jmp {u16[44]}")
print(f"  PC 48: subleq mem[{u16[48]}], mem[{u16[49]}], jmp {u16[50]}")
print(f"  PC 90: subleq mem[{u16[90]}], mem[{u16[91]}], jmp {u16[92]}")
print(f"  PC 96: subleq mem[{u16[96]}], mem[{u16[97]}], jmp {u16[98]}")

print(f"\nTotal u16 words: {len(u16)}")
print(f"Bitmap starting index: {264} (0x{264*2:04x}), total remaining words: {len(u16)-264}")

