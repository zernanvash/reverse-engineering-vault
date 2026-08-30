#!/usr/bin/env python3
"""
solve.py — Brute-force solver for the decoded ohfrick payload.

Payload (captured from code.py after full deobfuscation):

    f,i,o=input("f:"),int,ord
    assert len(f)==14
    T=[f[8]=="_",5**2*2==i(f[1:3]),f[0]==str(True)[-1],
       "reset"==f[5]+f[0]+f[9]+f[0]+f[3],
       f[12]+f[i(f[-1])**2]==str(credits).strip()[4:6]]
    F=[i(f[4])+i(f[6])!=i(f[11]),o(f[7])+2!=o(f[0]),i(f[11])%2,
       str(None)[::-i(f[6])][:2]!=f[0]+f[10],
       i(f[6])**i(f[i(f[6])])>i(f[-1])]
    assert all(T)
    assert not any(F)
    print("o"+f[-2])

The solver enumerates the unknown character positions and applies the exact
T/F predicates. Survivors are then verified by executing the real payload.
"""
import itertools
import subprocess
import sys

PAYLOAD = (
    'f,i,o=input("f:"),int,ord\n'
    'assert len(f)==14\n'
    'T=[f[8]=="_",5**2*2==i(f[1:3]),f[0]==str(True)[-1],'
    '"reset"==f[5]+f[0]+f[9]+f[0]+f[3],'
    'f[12]+f[i(f[-1])**2]==str(credits).strip()[4:6]]\n'
    'F=[i(f[4])+i(f[6])!=i(f[11]),o(f[7])+2!=o(f[0]),i(f[11])%2,'
    'str(None)[::-i(f[6])][:2]!=f[0]+f[10],'
    'i(f[6])**i(f[i(f[6])])>i(f[-1])]\n'
    'assert all(T)\n'
    'assert not any(F)\n'
    'print("o"+f[-2])\n'
)

# Known fixed positions from T/F (derived analytically, re-verified below):
# f[0]='e' f[1]='5' f[2]='0' f[3]='t' f[5]='r' f[7]='c' f[8]='_' f[9]='s'
DIGITS = "0123456789"
ALNUM = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"


def check_candidate(f):
    i, o = int, ord
    if len(f) != 14:
        return False
    try:
        T = [f[8] == "_", 5 ** 2 * 2 == i(f[1:3]), f[0] == str(True)[-1],
             "reset" == f[5] + f[0] + f[9] + f[0] + f[3],
             f[12] + f[i(f[-1]) ** 2] == str(credits).strip()[4:6]]
        F = [i(f[4]) + i(f[6]) != i(f[11]), o(f[7]) + 2 != o(f[0]),
             i(f[11]) % 2,
             str(None)[::-i(f[6])][:2] != f[0] + f[10],
             i(f[6]) ** i(f[i(f[6])]) > i(f[-1])]
    except Exception:
        return False
    return all(T) and not any(F)


def main():
    hits = []
    # Fixed skeleton from the constraints
    for f4, f6, f10, f11, f12, f13 in itertools.product(
            DIGITS, DIGITS, ALNUM, DIGITS, ALNUM, DIGITS):
        f = "e50t" + f4 + "r" + f6 + "c_s" + f10 + f11 + f12 + f13
        if check_candidate(f):
            hits.append(f)
    print(f"constraint-only candidates: {len(hits)}")
    for h in hits:
        print(" ", h)

    # Verify against the REAL payload (benign: reads stdin, asserts, prints)
    verified = []
    for h in hits:
        r = subprocess.run([sys.executable, "-c", PAYLOAD],
                           input=h + "\n", capture_output=True, text=True,
                           timeout=30)
        if r.returncode == 0:
            verified.append((h, r.stdout.strip()))
    print(f"\npayload-verified: {len(verified)}")
    for h, out in verified:
        print(f"  input={h!r}  output={out!r}")


if __name__ == "__main__":
    main()
