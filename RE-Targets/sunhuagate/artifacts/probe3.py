#!/usr/bin/env python3

from pwn import *
import re

HOST = "tcp.sasc.tf"
PORT = 6767
SN = b"SHCTDDJ0000001"

context.log_level = "info"


def recv_until_menu(io, timeout=1.0):
    data = b""

    while True:
        try:
            chunk = io.recv(timeout=timeout)
        except EOFError:
            return data

        if not chunk:
            return data

        data += chunk

        if b">> " in data:
            return data

        timeout = 0.1


def wait_menu(io):
    return recv_until_menu(io)


def choose(io, n):
    wait_menu(io)
    log.info(f"MENU -> {n}")
    io.sendline(str(n).encode())


def add(io):
    choose(io, 3)

    io.recvuntil(b"[ \xe5\xba\x8f\xe5\x88\x97\xe5\x8f\xb7 ] >> ")
    io.sendline(SN)

    return wait_menu(io)


def resize(io, n):
    choose(io, 4)

    data = io.recvuntil(b">> ")
    print(data.decode(errors="replace"), end="")

    # serial
    io.sendline(SN)

    data = io.recvuntil(b">> ")
    print(data.decode(errors="replace"), end="")

    # fields are:
    # ch
    # dat
    # st
    io.sendline(b"dat")

    data = io.recvuntil(b">> ")
    print(data.decode(errors="replace"), end="")

    log.info(f"RESIZE -> {n}")
    io.sendline(str(n).encode())

    data = wait_menu(io)

    if data:
        print(data.decode(errors="replace"), end="")

    return data


def make_stream(values):
    body = b"l"

    for x in values:
        body += b"f"
        body += str(x).encode()
        body += b"q"

    body += b"q"

    return (
        str(len(SN)).encode()
        + b":"
        + SN
        + b"d3:dat"
        + body
        + b"q"
    )


def send_values(io, values):
    choose(io, 6)

    data = io.recvuntil(b">> ")
    print(data.decode(errors="replace"), end="")

    payload = make_stream(values)

    log.info(f"VALUES -> {values}")
    log.info(f"STREAM -> {payload!r}")

    io.sendline(payload)

    data = wait_menu(io)

    if data:
        print(data.decode(errors="replace"), end="")

    return data


def state(io):
    choose(io, 2)

    data = io.recvuntil(b">> ")
    print(data.decode(errors="replace"), end="")

    io.sendline(SN)

    data = wait_menu(io)

    text = data.decode(errors="replace")

    print(text, end="")

    m = re.search(r"\* Values\s*: (.*)", text)

    if m:
        log.success("VALUES = " + m.group(1))

    return data


def test(io, capacity, values):
    log.info("")
    log.info("=" * 70)
    log.info(f"CAPACITY {capacity}")
    log.info("=" * 70)

    resize(io, capacity)
    send_values(io, values)
    state(io)


def main():

    io = remote(HOST, PORT)

    log.success(f"Connected to {HOST}:{PORT}")

    wait_menu(io)

    # ---------------------------------------------------------
    # Create device
    # ---------------------------------------------------------

    log.info("Adding TDDJ")
    add(io)

    # ---------------------------------------------------------
    # Establish a known state
    # ---------------------------------------------------------

    test(io, 16, list(range(1, 17)))

    # ---------------------------------------------------------
    # SHRINK populated vector
    # ---------------------------------------------------------

    test(io, 8, [100, 101, 102, 103])

    test(io, 4, [200, 201, 202, 203, 204, 205])

    test(io, 2, [300, 301, 302, 303])

    test(io, 1, [400, 401, 402])

    # ---------------------------------------------------------
    # Grow again
    # ---------------------------------------------------------

    test(io, 2, [500, 501, 502, 503])

    test(io, 4, [600, 601, 602, 603, 604, 605])

    test(io, 8, list(range(700, 712)))

    # ---------------------------------------------------------
    # Important formatter boundary
    # ---------------------------------------------------------

    test(io, 23, list(range(800, 830)))

    test(io, 24, list(range(900, 935)))

    test(io, 25, list(range(1000, 1040)))

    # ---------------------------------------------------------
    # Large but reasonable allocation
    # ---------------------------------------------------------

    test(io, 32, list(range(1100, 1140)))

    # ---------------------------------------------------------
    # Keep connection alive for manual inspection if desired
    # ---------------------------------------------------------

    log.success("All nonzero resize tests completed.")

    io.close()


if __name__ == "__main__":
    main()
