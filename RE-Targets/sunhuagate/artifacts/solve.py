#!/usr/bin/env python3

from pwn import *
import re

HOST = "tcp.sasc.tf"
PORT = 6767

context.log_level = "info"

SN = b"SHCTDDJ0000001"


def drain(io, timeout=0.4):
    data = b""

    while True:
        chunk = io.recv(timeout=timeout)

        if not chunk:
            break

        data += chunk
        timeout = 0.1

    return data


def menu(io, choice):
    drain(io)
    io.sendline(str(choice).encode())
    return drain(io)


def add(io):
    menu(io, 3)

    io.sendline(SN)

    return drain(io)


def stream(io, payload):
    menu(io, 6)

    log.info("STREAM: %r", payload)

    io.sendline(payload)

    return drain(io)


def state(io):
    menu(io, 2)

    io.sendline(SN)

    data = drain(io)

    print("\n========== STATE ==========")
    print(data.decode(errors="replace"))
    print("===========================\n")

    return data


def make_dat(values):
    """
    Build:

        14:SHCTDDJ0000001d3:datl
            f<value>q
            ...
        q
        q
    """

    body = b"l"

    for x in values:
        body += b"f" + str(x).encode() + b"q"

    body += b"q"

    return (
        str(len(SN)).encode()
        + b":"
        + SN
        + b"d"
        + b"3:dat"
        + body
        + b"q"
    )


def main():

    io = remote(HOST, PORT)

    drain(io, 2)

    # ---------------------------------------------------------
    # Create device
    # ---------------------------------------------------------

    log.info("Creating TDDJ")

    add(io)

    state(io)

    # ---------------------------------------------------------
    # Basic dat test
    # ---------------------------------------------------------

    payload = make_dat([1.0])

    stream(io, payload)

    state(io)

    # ---------------------------------------------------------
    # Multiple values
    # ---------------------------------------------------------

    payload = make_dat([
        1.0,
        2.0,
        3.0,
        4.0,
        5.0,
    ])

    stream(io, payload)

    state(io)

    # ---------------------------------------------------------
    # Boundary-sized list
    # ---------------------------------------------------------

    payload = make_dat(
        [float(i) for i in range(32)]
    )

    stream(io, payload)

    state(io)

    # ---------------------------------------------------------
    # Return to normal menu interaction.
    # ---------------------------------------------------------

    log.info("Probe complete.")

    drain(io)

    io.close()


if __name__ == "__main__":
    main()
