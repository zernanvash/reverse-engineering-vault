from Crypto.Util.number import getPrime
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import hashlib
import secrets

bits = 8192
samp = 7
deg = 40

def geninstance():
    p = getPrime(bits)
    x = secrets.randbelow(p)
    a = secrets.randbelow(p)
    arr = []
    for _ in range(samp):
        tot = 0
        for j in range(deg):
            tot += a*pow(x, j, p)*(1 - secrets.randbelow(3))
        tot %= p
        arr.append(tot)
    return (p, arr), x

pub, x = geninstance()

key = hashlib.sha256(str(x).encode()).digest()
flag = open("flag.txt", "rb").read()
cipher = AES.new(key, AES.MODE_ECB)
with open("output.txt", "w") as f:
    print(f"{pub = }", file= f)
    print(f"encflag = bytes.fromhex('{cipher.encrypt(pad(flag, 16)).hex()}')", file= f)