with open('/home/kaizo/kapersky/rev/bitlocker/biblocker_5d741069dd2afdda', 'rb') as f:
    data = bytearray(f.read())

offset = 0x3c90
print("Original bytes at 0x3c90:", data[offset:offset+8].hex())

data[offset:offset+3] = b'\x31\xc0\xc3'

with open('/home/kaizo/reverse-engineering-vault/RE-Targets/bitlocker/artifacts/biblocker_patched', 'wb') as f:
    f.write(data)

print("Patched binary written successfully.")
