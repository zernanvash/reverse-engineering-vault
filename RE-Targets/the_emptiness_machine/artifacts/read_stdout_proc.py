from pwn import *

elf = ELF('/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine', checksec=False)
libc = ELF('/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/libc.so.6', checksec=False)

loader = '/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2'
libc_dir = '/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc'

# We can run GDB script directly targeting the process PID or using pwn.gdb
# Or we can write a Python script that uses /proc/PID/mem to read stdout memory!

p = process([loader, '--library-path', libc_dir, elf.path])
print("PID:", p.pid)

# Read memory maps of process
maps = open(f"/proc/{p.pid}/maps").read()
libc_base = None
for line in maps.splitlines():
    if "libc.so" in line and "r--p" in line:
        libc_base = int(line.split("-")[0], 16)
        break

print(f"libc_base: {hex(libc_base)}")
stdout_addr = libc_base + libc.symbols['_IO_2_1_stdout_']
print(f"stdout_addr: {hex(stdout_addr)}")

# Read initial prompt
prompt = p.recvuntil(b": ")
print("Prompt 1 received.")

# Read stdout struct from /proc/PID/mem
mem = open(f"/proc/{p.pid}/mem", "rb")
mem.seek(stdout_addr)
stdout_bytes = mem.read(0xe0)
mem.close()

print("Original stdout struct before scanf:")
print(hexdump(stdout_bytes))

p.close()
