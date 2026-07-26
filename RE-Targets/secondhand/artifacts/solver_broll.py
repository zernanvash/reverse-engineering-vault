"""Solve the b_roll 28-byte checksum to find the flag."""
import struct

BINARY = '/home/kaizo/reverse-engineering-vault/RE-Targets/secondhand/secondhand'

with open(BINARY, 'rb') as f:
    data = bytearray(f.read())

# Expected bytes at 0x402040
expected = bytes(data[0x402040 - 0x400000 : 0x402040 - 0x400000 + 28])

def rol3(x: int) -> int:
    return ((x << 3) | (x >> 5)) & 0xff

def ror3(x: int) -> int:
    return ((x >> 3) | (x << 5)) & 0xff

esi = 0
ecx = 0x5a
flag_bytes = []

for rdx in range(28):
    r8 = (ror3(expected[rdx] ^ (ecx & 0xff)) - (esi & 0xff)) & 0xff
    flag_bytes.append(r8)
    ecx = (ecx + r8) & 0xffffffff
    esi = (esi + 0x1f) & 0xffffffff

flag = bytes(flag_bytes).decode('ascii')
print(f"Flag: {flag}")

# Verification
esi = 0
ecx = 0x5a
ok = True
for rdx in range(28):
    r8 = flag_bytes[rdx]
    check = rol3((r8 + esi) & 0xff) ^ (ecx & 0xff)
    if check != expected[rdx]:
        ok = False
    ecx = (ecx + r8) & 0xffffffff
    esi = (esi + 0x1f) & 0xffffffff

print(f"Verification: {'PASS' if ok else 'FAIL'}")
