#!/usr/bin/env python3
from pwn import *

HOST = "tcp.sasc.tf"
PORT = 6767

context.arch = "amd64"
context.log_level = args.LOG or "info"

TDDJ = b"SHCTDDJ0000001"


def start():
    if args.LOCAL:
        return process("./sunhuagate")
    return remote(HOST, PORT)


def menu(io, n):
    io.recvuntil(b">> ")
    io.sendline(str(n).encode())


def add(io, sn):
    menu(io, 3)

    io.recvuntil(b">> ")
    io.sendline(sn)

    # Don't try to parse the response too aggressively.
    return io.recvuntil(b">> ")


def edit(io, sn):
    menu(io, 4)

    io.recvuntil(b">> ")
    io.sendline(sn)

    # IMPORTANT:
    # editDeviceAggregation() prints the available fields,
    # then gives us another ">> " prompt.
    #
    # Return everything up to that prompt.
    return io.recvuntil(b">> ")


def main():
    io = start()

    log.success(f"connected to {HOST}:{PORT}")

    # Initial menu
    io.recvuntil(b">> ")

    # Add TDDJ
    log.info("Adding TDDJ: %s", TDDJ.decode())
    io.sendline(b"3")

    io.recvuntil(b">> ")
    io.sendline(TDDJ)

    data = io.recvuntil(b">> ")
    print(data.decode(errors="replace"))

    # Enter edit
    log.info("Entering editDeviceAggregation()")
    io.sendline(b"4")

    # Serial number
    io.recvuntil(b">> ")
    io.sendline(TDDJ)

    # At this point the program prints the field map.
    #
    # DO NOT send anything automatically.
    #
    # We want to see the actual available setter names.
    data = io.recvuntil(b">> ")

    print("\n========== TDDJ FIELDS ==========")
    print(data.decode(errors="replace"))
    print("=================================\n")

    log.info(
        "The next >> prompt is the field-selection prompt."
    )

    # Let the user interact with the actual setter.
    io.interactive()


if __name__ == "__main__":
    main()
