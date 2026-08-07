from pwn import *

elf = ELF('/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine', checksec=False)
libc = ELF('/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/libc.so.6', checksec=False)

loader = '/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2'
libc_dir = '/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc'

print("Method 1: loader + --library-path")
p1 = process([loader, '--library-path', libc_dir, elf.path])
print("PID:", p1.pid)
maps1 = open(f"/proc/{p1.pid}/maps").read()
for line in maps1.splitlines():
    if "libc.so" in line or "ld-linux" in line or "emptiness" in line:
        print("  ", line)
p1.close()

print("\nMethod 2: LD_PRELOAD")
p2 = process(elf.path, env={"LD_PRELOAD": libc.path, "LD_LIBRARY_PATH": libc_dir})
print("PID:", p2.pid)
maps2 = open(f"/proc/{p2.pid}/maps").read()
for line in maps2.splitlines():
    if "libc.so" in line or "ld-linux" in line or "emptiness" in line:
        print("  ", line)
p2.close()
