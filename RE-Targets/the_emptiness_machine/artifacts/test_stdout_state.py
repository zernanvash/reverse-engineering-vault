import sys
from pwn import *

elf = ELF('/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine', checksec=False)
libc = ELF('/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/libc.so.6', checksec=False)

loader = '/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2'
libc_dir = '/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc'

def test_payload(p1):
    p = process([loader, '--library-path', libc_dir, elf.path])
    prompt = p.recvuntil(b": ")
    p.sendline(p1)
    try:
        res = p.recv(timeout=1)
    except Exception as e:
        res = b"ERROR: " + str(e).encode()
    p.close()
    return res

print("Test 1: 40 'A's")
res1 = test_payload(b"A" * 40)
print("Len:", len(res1))
print(hexdump(res1))
