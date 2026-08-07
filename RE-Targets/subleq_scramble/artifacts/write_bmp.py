import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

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

# Scale up 4x for visual readability
scale = 4
width = 80 * scale
height = 39 * scale

# BMP row padding (must be multiple of 4 bytes)
row_bytes_unpadded = width * 3
padding = (4 - (row_bytes_unpadded % 4)) % 4
row_bytes = row_bytes_unpadded + padding

pixel_data_size = row_bytes * height
file_size = 54 + pixel_data_size

# Create 24-bit BMP file in pure Python
header = bytearray()
header += b'BM'                                # Signature
header += struct.pack('<I', file_size)         # File size
header += b'\x00\x00\x00\x00'                  # Reserved
header += struct.pack('<I', 54)                # Pixel data offset
header += struct.pack('<I', 40)                # DIB Header size
header += struct.pack('<i', width)             # Width
header += struct.pack('<i', -height)           # Height (negative = top-down)
header += struct.pack('<H', 1)                 # Color planes
header += struct.pack('<H', 24)                # Bits per pixel
header += struct.pack('<I', 0)                 # Compression (BI_RGB)
header += struct.pack('<I', pixel_data_size)   # Image size
header += struct.pack('<i', 2835)              # X resolution (pixels/m)
header += struct.pack('<i', 2835)              # Y resolution (pixels/m)
header += struct.pack('<I', 0)                 # Colors in palette
header += struct.pack('<I', 0)                 # Important colors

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

bmp_path = "/home/kaizo/reverse-engineering-vault/RE-Targets/subleq_scramble/artifacts/flag_unscrambled.bmp"
with open(bmp_path, "wb") as f:
    f.write(header + bmp_data)

print(f"Successfully generated clean 24-bit BMP image at: {bmp_path}")

