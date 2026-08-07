#!/usr/bin/env python3
"""
vm_disasm.py — Disassembler for the Omega (l3akCTF rev_omega) PRX VM.

Encoding (u32 little-endian word W), transcribed 1:1 from the decompiled
dispatcher FUN_00101c60 in the stripped `executor` ELF (Ghidra):

  primary opcode P = (W >> 11) & 0x3f
  X-form secondary S = W & 0x3f      (used when P == 6)
  rS = (W >> 6) & 0x1f   rB = (W >> 17) & 0x1f   rA = (W >> 22) & 0x1f
  X-form const shift c = (W >> 24) >> 3  = bits 27-31
  D-form immediate (scrambled 16-bit, sign-extended from bit 15 for
  arithmetic/memory; unsigned for andi/xori/ori/lis/cmplwi):
     imm16 = (W & 0x3f) | (((W >> 27) & 0x1f) << 6) | (((W >> 17) & 0x1f) << 11)
  relative branch:  NIA = PC + 4 + imm16_signed * 4   (cases 1,4,0x12,0x30,0x33)
  b-form absolute (P==3, and P==0x32 = bl with LR=PC+8):
     li26 = ((W >> 0x1b) << 6) | (W & 0x3f) | ((W >> 1) & 0x3e00000)
            | ((W & 0x7c0) << 10) | ((W >> 6) & 0xf800)
     NIA = (PC + 4) & 0xf0000000 | (li26 << 2)
  X-form dest register = bits 17-21 (rB field); D-form dest = bits 6-10 (rS).

Branch polarity (VERIFIED against decompile):
  case 4  (bne): rA != rS -> branch
  case 0x30 (beq): rA == rS -> branch
  case 1 (blt/bge on sign, W&0x40 inverts rA; W&0x400 sets LR=PC+8)
  case 0x12 (blez): rA <= 0 -> branch ;  case 0x33 (bgtz): rA >= 1 -> branch

Special VM registers (uint32 array):
  [0x1f] LR, [0x20] PC(64-bit stored, low = [0x21]), [0x22] REM, [0x23] QUOT,
  [0x29] state (0=run, 1=halt), [0x2a] exit status
Syscall numbers in r2, args r4,r5,r6; ret r2, error flag r7:
  0xfa1 exit, 0xfa3 read, 0xfa4 write, 0xfa5 open, 0xfa6 close, 0xfb3 lseek
"""
import sys

def imm16(w):
    i = (w & 0x3f) | (((w >> 27) & 0x1f) << 6) | (((w >> 17) & 0x1f) << 11)
    if i & 0x8000:
        i -= 0x10000
    return i

def imm16u(w):
    return (w & 0x3f) | (((w >> 27) & 0x1f) << 6) | (((w >> 17) & 0x1f) << 11)

def li26(w):
    return ((w >> 0x1b) << 6) | (w & 0x3f) | ((w >> 1) & 0x3e00000) | \
           ((w & 0x7c0) << 10) | ((w >> 6) & 0xf800)

X = {
    0x02: "trap",      # halt, exit status 0x85
    0x03: "add", 0x31: "add", 0x04: "sub", 0x1d: "sub",
    0x08: "mullw",    # QUOT=mullo(sA*sS) REM=mulhi (signed)
    0x0b: "divw",     # QUOT=sA/sS REM=sA%sS (signed)
    0x0c: "mulhwu",   # QUOT=low(ua*uS) REM=high (unsigned)
    0x10: "cmpw",     # rB <- (int)rA < (int)rS
    0x11: "sc",       # syscall
    0x17: "nor",      # rB <- ~(rA | rS)
    0x18: "srw",      # rB <- rS >> (rA&0x1f) unsigned
    0x19: "sraw",     # rB <- rS >> (rA&0x1f) signed
    0x1a: "mfhi",     # rB <- REM
    0x1c: "cmplw",    # rB <- (uint)rA < (uint)rS
    0x1e: "mtmq",     # QUOT <- rA
    0x1f: "srwi",     # rB <- rS >> c (const)
    0x22: "mtrm",     # REM <- rA
    0x26: "slw",      # rB <- rS << (rA&0x1f)
    0x29: "jr",       # NIA <- rA
    0x2d: "srawi",    # rB <- rS >> c arithmetic (const)
    0x30: "blrl",     # dest(bits17-21 or LR) <- PC+8 ; NIA <- rA
    0x32: "and",      # rB <- rA & rS
    0x33: "divwu",    # QUOT=ua/uS REM=ua%uS (unsigned)
    0x36: "mflo",     # rB <- QUOT
    0x37: "xor",      # rB <- rA ^ rS
    0x3a: "slwi",     # rB <- rS << c (const)
    0x3b: "or",       # rB <- rA | rS
}

def disasm(addr, w):
    P = (w >> 11) & 0x3f
    rS = (w >> 6) & 0x1f
    rA = (w >> 22) & 0x1f
    rB = (w >> 17) & 0x1f
    imm = imm16(w)
    if P == 1:
        if w & 0x40:
            cond = "~r%d<0" % rA
        else:
            cond = "r%d<0" % rA
        link = " lr" if (w & 0x400) else ""
        return "b%s%s rel=%+d -> 0x%08x" % (cond, link, imm, (addr + 4 + imm * 4) & 0xffffffff)
    if P == 3:
        tgt = ((addr + 4) & 0xf0000000) | ((li26(w) << 2) & 0xffffffff)
        return "b 0x%08x" % tgt
    if P == 4:
        return "bne r%d,r%d rel=%+d -> 0x%08x" % (rA, rS, imm, (addr + 4 + imm * 4) & 0xffffffff)
    if P == 6:
        S = w & 0x3f
        m = X.get(S, "op_%02x" % S)
        if S == 0x11:
            return "sc"
        if S == 0x02:
            return "trap"
        if S == 0x29:
            return "jr r%d" % rA
        if S == 0x30:
            d = "r%d" % rB if (w & 0x3e0000) else "lr"
            return "blrl %s <- pc+8 ; jr r%d" % (d, rA)
        if S in (0x1e, 0x22):
            return "%s r%d" % (m, rA)
        if S in (0x1f, 0x2d, 0x3a):
            c = (w >> 0x18) >> 3
            return "%s r%d,r%d,%d" % (m, rB, rS, c)
        if S == 0x1a or S == 0x36:
            return "%s r%d" % (m, rB)
        if S in (0x10, 0x1c):
            return "%s r%d,r%d,r%d" % (m, rB, rA, rS)
        if S in (0x3, 0x31, 0x4, 0x1d, 0x17, 0x18, 0x19, 0x26, 0x32, 0x33, 0x37, 0x3b):
            return "%s r%d,r%d,r%d" % (m, rB, rS, rA)
        if S in (0x8, 0xc, 0xb):
            return "%s r%d,r%d" % (m, rA, rS)
        return "%s (W=%08x)" % (m, w)
    if P in (8, 0x27):
        return "lwz r%d,%d(r%d)" % (rS, imm, rA)
    if P == 0xa:
        return "lhz r%d,%d(r%d)" % (rS, imm, rA)
    if P == 0xd:
        return "andi r%d,r%d,%#x" % (rS, rA, imm16u(w))
    if P in (0xe, 0x34, 0x3c):
        return "lbz r%d,%d(r%d)" % (rS, imm, rA)
    if P == 0xf:
        return "xori r%d,r%d,%#x" % (rS, rA, imm16u(w))
    if P in (0x11, 0x18):
        return "stb r%d,%d(r%d)" % (rS, imm, rA)
    if P == 0x12:
        return "blez r%d rel=%+d -> 0x%08x" % (rA, imm, (addr + 4 + imm * 4) & 0xffffffff)
    if P == 0x1c:
        return "ori r%d,r%d,%#x" % (rS, rA, imm16u(w))
    if P == 0x1e:
        return "lis r%d,%#x" % (rS, (imm16u(w) << 16) & 0xffffffff)
    if P == 0x21:
        return "stw r%d,%d(r%d)" % (rS, imm, rA)
    if P in (0x25, 0x35):
        return "addi r%d,r%d,%d" % (rS, rA, imm)
    if P == 0x2a:
        return "lha r%d,%d(r%d)" % (rS, imm, rA)
    if P == 0x30:
        return "beq r%d,r%d rel=%+d -> 0x%08x" % (rA, rS, imm, (addr + 4 + imm * 4) & 0xffffffff)
    if P == 0x31:
        return "sth r%d,%d(r%d)" % (rS, imm, rA)
    if P == 0x32:
        tgt = ((addr + 4) & 0xf0000000) | ((li26(w) << 2) & 0xffffffff)
        return "bl 0x%08x" % tgt
    if P == 0x33:
        return "bgtz r%d rel=%+d -> 0x%08x" % (rA, imm, (addr + 4 + imm * 4) & 0xffffffff)
    if P == 0x37:
        return "cmplwi r%d,r%d,%#x" % (rS, rA, imm16u(w))
    if P == 0x3d:
        return "cmpwi r%d,r%d,%d" % (rS, rA, imm)
    if P == 0x3e:
        return "stw r%d,%d(r%d)" % (rS, imm, rA)
    return "op_%02x (W=%08x)" % (P, w)


class PRX:
    def __init__(self, data):
        assert data[:4] == b"PRX\0"
        self.data = data
        self.version = data[4]
        self.entry = int.from_bytes(data[8:12], "little")
        self.flags = int.from_bytes(data[0xc:0x10], "little")
        self.auth = data[0x10:0x30]
        nsegs = data[5]
        self.segs = []
        for i in range(nsegs):
            off = 0x30 + i * 16
            foff, vaddr, fsz, msz = [int.from_bytes(data[off + j:off + j + 4], "little") for j in (0, 4, 8, 12)]
            if fsz == 0xffffffff:
                fsz = len(data) - foff
            self.segs.append((foff, vaddr, fsz, msz))
        top = 0
        for (foff, vaddr, fsz, msz) in self.segs:
            end = vaddr + max(msz, fsz)
            if end > top:
                top = end
        self.mem = bytearray(top)
        for (foff, vaddr, fsz, msz) in self.segs:
            self.mem[vaddr:vaddr + fsz] = data[foff:foff + fsz]

    def w(self, addr):
        return int.from_bytes(self.mem[addr:addr + 4], "little")

    def disasm_range(self, start=0, count=None):
        lines = []
        if count is None:
            count = (len(self.mem) - start) // 4
        for i in range(count):
            a = start + i * 4
            w = self.w(a)
            if w == 0:
                continue
            lines.append("%08x: %08x  %s" % (a, w, disasm(a, w)))
        return lines


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "verifier.prx"
    prx = PRX(open(path, "rb").read())
    print("== %s  entry=0x%08x auth=%s" % (path, prx.entry, prx.auth.hex()))
    for s in prx.segs:
        print("   seg foff=%#x vaddr=%#x fsz=%#x msz=%#x" % s)
    print()
    for line in prx.disasm_range(prx.entry & 0xfffffff0, (len(prx.mem) - (prx.entry & 0xfffffff0)) // 4):
        print(line)


if __name__ == "__main__":
    main()
