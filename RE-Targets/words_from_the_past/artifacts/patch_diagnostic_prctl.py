#!/usr/bin/env python3
"""Create an analysis-only binary copy with the prctl call at 0x175c NOPed."""

from pathlib import Path


SOURCE = Path(
    "/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/"
    "words_from_the_past/words_from_the_past"
)
OUTPUT = Path(__file__).with_name("words_from_the_past_no_prctl")
CALL_OFFSET = 0x175C
EXPECTED = bytes.fromhex("e87ff9ffff")


data = bytearray(SOURCE.read_bytes())
assert data[CALL_OFFSET : CALL_OFFSET + 5] == EXPECTED
data[CALL_OFFSET : CALL_OFFSET + 5] = b"\x90" * 5
OUTPUT.write_bytes(data)
OUTPUT.chmod(0o755)
print(OUTPUT)
