#!/usr/bin/env python3
"""Read the fork child's maps while it waits for the first five bytes."""

from pathlib import Path
from time import sleep

from pwn import process


TARGET = "/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/words_from_the_past"
DIAGNOSTIC_BINARY = (
    "/home/kaizo/reverse-engineering-vault/RE-Targets/words_from_the_past/"
    "artifacts/runtime/words_from_the_past_no_prctl"
)


io = process(
    [DIAGNOSTIC_BINARY],
    cwd=TARGET,
)
io.recvuntil(b"fast and lethal..\n")
sleep(0.2)
children = Path(f"/proc/{io.pid}/task/{io.pid}/children").read_text().split()
print(f"parent={io.pid} children={children}")
for child in children:
    print(Path(f"/proc/{child}/maps").read_text())
io.close()
