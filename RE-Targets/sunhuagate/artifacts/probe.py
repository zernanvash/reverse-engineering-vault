#!/usr/bin/env python3
from pwn import *

HOST = "tcp.sasc.tf"
PORT = 6767

context.log_level = "info"

SN = b"SHCTDDJ0000001"


def start():
    return remote(HOST, PORT)


def wait_menu(io):
    io.recvuntil(b">> ")


def main():
    io = start()

    # Add TDDJ
    wait_menu(io)
    io.sendline(b"3")

    io.recvuntil(b">> ")
    io.sendline(SN)

    io.recvuntil(b">> ")

    # Enter edit
    io.sendline(b"4")

    io.recvuntil(b">> ")
    io.sendline(SN)

    # Field list
    data = io.recvuntil(b">> ")

    print(data.decode(errors="replace"))

    # --------------------------------------------------
    # Probe CH
    # --------------------------------------------------

    log.info("Selecting ch")

    io.sendline(b"ch")

    data = io.recv(timeout=2)

    print("\n========== CH RESPONSE ==========")
    print(data.decode(errors="replace"))
    print("=================================\n")

    io.interactive()


if __name__ == "__main__":
    main()
