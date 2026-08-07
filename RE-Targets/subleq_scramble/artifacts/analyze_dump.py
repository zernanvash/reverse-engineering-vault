import struct
import sys

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words = list(struct.unpack(f"<{len(raw)//4}i", raw))
print(f"Total words: {len(words)} ({len(raw)} bytes)")

# Print first 60 words
for i in range(0, min(120, len(words)), 3):
    print(f"[{i:4d}] {words[i]:6d}, {words[i+1]:6d}, {words[i+2]:6d}")

# Search for any patterns, non-zero areas, structures
print("\n--- Non-zero ranges ---")
start = None
for i, w in enumerate(words):
    if w != 0 and start is None:
        start = i
    elif w == 0 and start is not None:
        print(f"Range [{start:4d}..{i-1:4d}] length {i-start}")
        start = None
if start is not None:
    print(f"Range [{start:4d}..{len(words)-1:4d}] length {len(words)-start}")
