#!/usr/bin/env python3
from pwn import *

HOST = "tcp.sasc.tf"
PORT = 6767

context.log_level = "debug"

SN = b"SHCTDDJ0000001"

io = remote(HOST, PORT)

# Main menu
io.recvuntil(b">> ")
io.sendline(b"3")

# Add TDDJ
io.recvuntil(b">> ")
io.sendline(SN)

# Main menu
io.recvuntil(b">> ")
io.sendline(b"4")

# Edit -> serial number
io.recvuntil(b">> ")
io.sendline(SN)

# Field list
data = io.recvuntil(b">> ")

print("\n========== FIELD LIST ==========")
print(data.decode(errors="replace"))
print("================================")

# Select field #2
log.info("Sending field selector: 2")
io.sendline(b"2")

# Capture what happens next
data = io.recv(timeout=3)

print("\n========== RESPONSE ==========")
print(data.decode(errors="replace"))
print("==============================")

io.interactive()
