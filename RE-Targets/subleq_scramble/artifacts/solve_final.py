import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"
BMP_PATH = "/home/kaizo/reverse-engineering-vault/RE-Targets/subleq_scramble/artifacts/flag_unscrambled.bmp"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

# Execute forward SUBLEQ simulation and track bitmap state modifications
pc = 3
steps = 0
mods = []

while pc < len(mem) and pc != 65535:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    if b >= 264:
        mods.append((steps, b, val_b, new_b_u))
        
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
    else:
        pc += 3
        
    steps += 1

unscrambled_mem = list(mem)
for step, addr, val_before, val_after in reversed(mods):
    unscrambled_mem[addr] = val_before

bmp_orig = unscrambled_mem[264:264 + 3192]

# Build 24-bit scaled BMP
scale = 4
width = 80 * scale
height = 39 * scale

row_bytes_unpadded = width * 3
padding = (4 - (row_bytes_unpadded % 4)) % 4
row_bytes = row_bytes_unpadded + padding

pixel_data_size = row_bytes * height
file_size = 54 + pixel_data_size

header = bytearray()
header += b'BM'
header += struct.pack('<I', file_size)
header += b'\x00\x00\x00\x00'
header += struct.pack('<I', 54)
header += struct.pack('<I', 40)
header += struct.pack('<i', width)
header += struct.pack('<i', -height)
header += struct.pack('<H', 1)
header += struct.pack('<H', 24)
header += struct.pack('<I', 0)
header += struct.pack('<I', pixel_data_size)
header += struct.pack('<i', 2835)
header += struct.pack('<i', 2835)
header += struct.pack('<I', 0)
header += struct.pack('<I', 0)

bmp_data = bytearray()
for y in range(39):
    for sy in range(scale):
        row = bytearray()
        for x in range(80):
            val = bmp_orig[y * 80 + x]
            color = b'\xff\xff\xff' if val != 0 else b'\x00\x00\x00'
            row += color * scale
        row += b'\x00' * padding
        bmp_data += row

with open(BMP_PATH, "wb") as f:
    f.write(header + bmp_data)

print(f"Executed {steps} steps.")
print(f"Original bitmap non-zero cells: {sum(1 for x in bmp_orig if x != 0)}")
print(f"Saved final solver rendered image to: {BMP_PATH}")

