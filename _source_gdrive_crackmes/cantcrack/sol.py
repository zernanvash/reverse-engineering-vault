key = 'YYXVRsqswKSP'
pw = ['-'] * 14

for i in range(5):
    pw[i] = chr(ord(key[i]) ^ 0x37)

for i in range(6, 10):
    pw[i] = chr(ord(key[i-1]) ^ 0x41)

for i in range(11, 14):
    pw[i] = chr(ord(key[i-2]) ^ 0x23)

print(''.join([x for x in pw]))
