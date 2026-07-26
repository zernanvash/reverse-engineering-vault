import struct
import uuid

# Read the original binary
with open('/home/kaizo/challenges/rev/junior_crypt/goingtoofaraway5.exe', 'rb') as f:
    data = bytearray(f.read())

# Patch 1: JNZ at 0x40105C -> JMP 0x401169
# Original: 0F 85 xx xx xx xx (JNZ rel32)
# Change to: E9 xx xx xx xx (JMP rel32)
# Address 0x40105C, file offset = 0x105C - 0x1000 + 0x200 = 0x25C (after .text base)
text_base_file = 0x200  # .text section raw offset
text_base_vaddr = 0x1000

def vaddr_to_file(vaddr):
    return vaddr - text_base_vaddr + text_base_file

# Patch 1: JNZ at 0x40105C -> JMP 0x401169
off1 = vaddr_to_file(0x40105C)
# JMP rel32 from 0x40105C to 0x401169: target - (source + 5) = 0x401169 - 0x401061 = 0x108
data[off1] = 0xE9  # JMP
data[off1+1:off1+5] = struct.pack('<i', 0x401169 - (0x40105C + 5))

# Patch 2: NOP at 0x4010B5 (JMP back to loop start)
off2 = vaddr_to_file(0x4010B5)
data[off2:off2+5] = b'\x90' * 5  # NOP

# Patch 3: NOP at 0x401132 (JMP back)
off3 = vaddr_to_file(0x401132)
data[off3:off3+5] = b'\x90' * 5  # NOP

# Write patched file
patched_path = f'/home/kaizo/challenges/rev/junior_crypt/goingtoofaraway5_patched.exe'
with open(patched_path, 'wb') as f:
    f.write(data)

print(f'Patched binary written to: {patched_path}')
