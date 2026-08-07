#!/usr/bin/env python3
"""
vm_asm.py — Encoder for the Omega (l3akCTF rev_omega) PRX VM.

Formulas transcribed from vm_disasm.py (which was verified against the
decompiled dispatcher FUN_00101c60) and corrected/verified by round-trip:
every instruction word in verifier.disasm.txt and echo.disasm.txt (692
instructions) must decode+re-encode to the identical word.

Encoding (u32 little-endian word W in file):
  P = (W>>11)&0x3f ; rS = (W>>6)&0x1f ; rA = (W>>22)&0x1f ; rB = (W>>17)&0x1f
  D-form imm16 (scrambled): imm = (W&0x3f) | (((W>>27)&0x1f)<<6) | (((W>>17)&0x1f)<<11)
  li26 (b/bl): li[0:6]=W[0:6], li[6:11]=W[27:32], li[11:16]=W[17:22],
               li[16:21]=W[6:11], li[21:26]=W[22:27]
"""
import sys

# ---------------------------------------------------------------- decode helpers
def imm16(w):
    i = (w & 0x3f) | (((w >> 27) & 0x1f) << 6) | (((w >> 17) & 0x1f) << 11)
    if i & 0x8000:
        i -= 0x10000
    return i

def li26(w):
    return ((w >> 0x1b) << 6) | (w & 0x3f) | ((w >> 1) & 0x3e00000) | \
           ((w & 0x7c0) << 10) | ((w >> 6) & 0xf800)

# ---------------------------------------------------------------- encoders
def encD(P, rS, rA, imm):
    """D-form: addi/lwz/stw/lbz/stb/lhz/sth/lha/andi/xori/ori/lis/cmplwi/cmpwi."""
    imm &= 0xffff
    return (P << 11) | (rA << 22) | (rS << 6) | (imm & 0x3f) | \
           (((imm >> 6) & 0x1f) << 27) | (((imm >> 11) & 0x1f) << 17)

def encBranch(P, rA, rS, imm):
    """Relative branches (P=1,4,0x12,0x30,0x33): target = addr+4+imm*4."""
    return encD(P, rS, rA, imm)

def encX(S, rD, rA, rS):
    """X-form register op (P==6): or/add/sub/xor/and/cmpw/cmplw/jr/sc..."""
    return (6 << 11) | S | (rA << 22) | (rS << 6) | (rD << 17)

def encXc(S, rD, rS, c):
    """X-form const shift (slwi 0x3a, srwi 0x1f, srawi 0x2d): c = 5-bit shift."""
    return (6 << 11) | S | (rS << 6) | (rD << 17) | ((c & 0x1f) << 27)

def encB(P, target):
    """Absolute branch b (P=3) / bl (P=0x32, LR=PC+8): li26 = target>>2."""
    li = (target >> 2) & 0x03ffffff
    return (P << 11) | (li & 0x3f) | (((li >> 6) & 0x1f) << 27) | \
           (((li >> 21) & 0x1f) << 22) | (((li >> 16) & 0x1f) << 6) | \
           (((li >> 11) & 0x1f) << 11)

# ---------------------------------------------------------------- convenience
ADDI = 0x25
ORI  = 0x1c
LIS  = 0x1e
LWZ  = 0x27
STW  = 0x21
LBZ  = 0x3c
STB  = 0x11   # dispatcher case 0x11: FUN_00102d50 mem_write8 byte store
OR   = 0x3b
SC   = 0x11   # X-form S (P==6): FUN_001031c0 syscall

def li(rD, value):
    """Load 32-bit value into rD: lis + ori (2 words)."""
    hi = (value >> 16) & 0xffff
    lo = value & 0xffff
    out = [encD(LIS, rD, 0, hi)]
    if lo:
        out.append(encD(ORI, rD, rD, lo))
    return out

def addi(rD, rA, imm):
    return encD(ADDI, rD, rA, imm)

def orr(rD, rA, rS):
    return encX(OR, rD, rA, rS)

def sc_ins():
    return encX(SC, 0, 0, 0)

def jr(rA):
    return encX(0x29, 0, rA, 0)

def trap():
    return encX(0x02, 0, 0, 0)

def to_bytes(words):
    return b"".join(w.to_bytes(4, "little") for w in words)

# ---------------------------------------------------------------- round-trip check
def roundtrip_check(disasm_path, code_lo, code_hi):
    """Parse a disasm file, re-encode every instruction line, compare to original word."""
    ok = bad = 0
    bad_list = []
    for line in open(disasm_path):
        line = line.strip()
        if not line or "  op_" in line or "==" in line or line.startswith("   seg"):
            continue
        parts = line.split()
        if len(parts) < 3 or not parts[0].startswith("0") or ":" not in parts[0]:
            continue
        addr = int(parts[0].rstrip(":"), 16)
        if not (code_lo <= addr < code_hi):
            continue
        try:
            w = int(parts[1], 16)
        except ValueError:
            continue
        m = parts[2]
        # re-encode from raw word fields
        P = (w >> 11) & 0x3f; S = w & 0x3f
        rS = (w >> 6) & 0x1f; rB = (w >> 17) & 0x1f; rA = (w >> 22) & 0x1f
        if P == 1:
            e = encBranch(P, rA, rS, imm16(w))
        elif P == 3:
            e = encB(P, ((addr + 4) & 0xf0000000) | ((li26(w) << 2) & 0xffffffff))
        elif P == 4:
            e = encBranch(P, rA, rS, imm16(w))
        elif P == 6:
            if S in (0x1f, 0x2d, 0x3a):
                e = encXc(S, rB, rS, (w >> 0x18) >> 3)
            else:
                e = encX(S, rB, rA, rS)
        elif P in (8, 0x27, 0xa, 0xe, 0x34, 0x3c, 0x11, 0x18, 0x21, 0x25, 0x35, 0x2a, 0x31, 0x3e):
            e = encD(P, rS, rA, imm16(w))
        elif P in (0xd, 0xf, 0x1c, 0x1e, 0x37):
            e = encD(P, rS, rA, imm16(w) & 0xffff)
        elif P == 0x12:
            e = encBranch(P, rA, 0, imm16(w))
        elif P == 0x30:
            e = encBranch(P, rA, rS, imm16(w))
        elif P == 0x32:
            e = encB(P, ((addr + 4) & 0xf0000000) | ((li26(w) << 2) & 0xffffffff))
        elif P == 0x33:
            e = encBranch(P, rA, 0, imm16(w))
        elif P == 0x3d:
            e = encD(P, rS, rA, imm16(w))
        else:
            continue
        if e == w:
            ok += 1
        else:
            bad += 1
            bad_list.append((addr, hex(w), hex(e), m))
    return ok, bad, bad_list


if __name__ == "__main__":
    base = "/home/kaizo/reverse-engineering-vault/RE-Targets/rev_omega/artifacts/"
    total_ok = total_bad = 0
    for name, lo, hi in [("echo.disasm.txt", 0x400000, 0x400270),
                         ("verifier.disasm.txt", 0x400000, 0x400930)]:
        ok, bad, bl = roundtrip_check(base + name, lo, hi)
        print("%s: OK=%d BAD=%d" % (name, ok, bad))
        for a, w, e, m in bl[:10]:
            print("   %08x: word=%s enc=%s %s" % (a, w, e, m))
        total_ok += ok
        total_bad += bad
    print("TOTAL OK=%d BAD=%d" % (total_ok, total_bad))
    sys.exit(1 if total_bad else 0)
