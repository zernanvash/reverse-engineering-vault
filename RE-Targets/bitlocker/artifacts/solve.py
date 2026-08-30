import hashlib
from Crypto.Cipher import AES

# 1. Dummy password used in GDB trace
password = b"AAAAAAAAAAAAAAAAAAAA"
h = hashlib.sha256(password).digest()
derived_dummy = bytes([h[i] ^ h[i+16] for i in range(16)])

# 2. Values captured at runtime in GDB
rsp_bytes = bytes.fromhex("e6cc58281fcef055a8d6ef8c84749dfa")
target_key = bytes.fromhex("d6b9ac3e973f597ab291bd21cb0db68a")

# 3. Calculate X and derived_key_correct
X = bytes([derived_dummy[i] ^ rsp_bytes[i] for i in range(16)])
derived_key_correct = bytes([target_key[i] ^ X[i] for i in range(16)])

print("Derived Key (hex):", derived_key_correct.hex())

# 4. Extract encrypted squashfs blob from binary
with open('/home/kaizo/kapersky/rev/bitlocker/biblocker_5d741069dd2afdda', 'rb') as f:
    binary_data = f.read()

# fs_img_begin: VA 0x3138 -> File offset 0x2138
# fs_img_end: VA 0x4148 -> File offset 0x3148
fs_begin = 0x2138
fs_end = 0x3148
encrypted_img = binary_data[fs_begin:fs_end]
print(f"Encrypted image size: {len(encrypted_img)} bytes")

# 5. Decrypt using AES-128-CBC
iv = b"blablablablablab"
cipher = AES.new(derived_key_correct, AES.MODE_CBC, iv)
decrypted_img = cipher.decrypt(encrypted_img)

# Remove PKCS7 padding
pad_len = decrypted_img[-1]
if 1 <= pad_len <= 16:
    decrypted_img = decrypted_img[:-pad_len]

# Save decrypted image
img_path = "/home/kaizo/reverse-engineering-vault/RE-Targets/bitlocker/artifacts/decrypted_fs.sqsh"
with open(img_path, 'wb') as f:
    f.write(decrypted_img)

print(f"Decrypted filesystem saved to {img_path}")

# Check magic and inspect strings for flag
print("First 16 bytes of decrypted image:", decrypted_img[:16].hex())
if decrypted_img.startswith(b"hsqs") or decrypted_img.startswith(b"sqsh"):
    print("Valid SquashFS header detected!")

# Print any strings matching flag pattern or text in the decrypted blob
import re
print("Strings found in decrypted filesystem image:")
for match in re.finditer(rb'[\x20-\x7e]{6,}', decrypted_img):
    s = match.group().decode('ascii', errors='ignore')
    if any(k in s.lower() for k in ['flag', 'htb', 'kaspersky', 'secret', 'key', 'ctf', '{']):
        print(" ->", s)
