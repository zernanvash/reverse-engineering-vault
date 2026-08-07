#!/usr/bin/env python3
"""
payload.py — VM payload builders for rev_omega (l3akCTF).

build_payload:      open(path) -> read(fd,buf,512) -> write(1,buf,n) -> exit
                    diag=True reports [res&0xff, errflag] after open and read.
build_probe_payload: open() several paths, report [res&0xff, err] per path.

Layouts (relative to V):
  code [0x0,0x100), path @0x100, scratch @0x140, buf @0x180, blob 0x300
  probe: code [0x0,0x200), paths @0x200, scratch @0x240, blob 0x400

Syscalls (verified from decompiled FUN_001031c0):
  r2 = number, r4/r5/r6 = args, r7 = error flag (0 = OK), r2 = result
  0xfa1 exit(status=r4&0xff), 0xfa3 read(fd,buf,len), 0xfa4 write(fd,buf,len),
  0xfa5 open(path,flags,mode)
Dispatcher facts: P=0x11 = stb (mem_write8), P=0x21 = stw, P=0x18 = partial
unaligned word store (FUN_00101b80) — do NOT use P=0x18 for byte stores.
"""
from vm_asm import li, addi, orr, sc_ins, encD, STB, to_bytes

PATH_OFF = 0x100
SCRATCH_OFF = 0x140
BUF_OFF = 0x180
BLOB_LEN = 0x300
CODE_MAX = 0x100

PROBE_CODE_MAX = 0x200
PROBE_SCRATCH_OFF = 0x280
PROBE_BLOB_LEN = 0x400


def report(r_lo, r_hi, scratch_v):
    """stb r_lo,0(r19); stb r_hi,1(r19); write(1, r19, 2).
    Requires r19 = scratch_v already loaded. Returns instruction words."""
    words = []
    words.append(encD(STB, r_lo, 19, 0))   # stb r_lo,0(r19)
    words.append(encD(STB, r_hi, 19, 1))   # stb r_hi,1(r19)
    words.append(addi(4, 0, 1))            # fd = stdout
    words.append(orr(5, 0, 19))            # buf = r19
    words.append(addi(6, 0, 2))            # len 2
    words.append(addi(2, 0, 0xfa4))        # write
    words.append(sc_ins())
    return words


def build_payload(path_str, V, diag=False):
    path_v = V + PATH_OFF
    buf_v = V + BUF_OFF
    scratch_v = V + SCRATCH_OFF

    code = []
    # ---- open ----
    code += li(18, path_v)          # r18 = path
    code.append(orr(4, 18, 0))
    code.append(addi(5, 0, 0))      # flags O_RDONLY
    code.append(addi(6, 0, 0))      # mode
    code.append(addi(2, 0, 0xfa5))
    code.append(sc_ins())
    code.append(orr(16, 0, 2))      # r16 = fd (or errno)
    if diag:
        code += li(19, scratch_v)
        code += report(2, 7, scratch_v)
    # ---- read ----
    code.append(orr(4, 0, 16))      # r4 = fd
    code += li(19, buf_v)
    code.append(orr(5, 19, 0))      # r5 = buf
    code.append(addi(6, 0, 0x200))  # len 512
    code.append(addi(2, 0, 0xfa3))
    code.append(sc_ins())
    code.append(orr(17, 0, 2))      # r17 = n
    if diag:
        code += li(19, scratch_v)
        code += report(2, 7, scratch_v)
    # ---- write flag content ----
    code.append(addi(4, 0, 1))      # fd 1
    code += li(19, buf_v)
    code.append(orr(5, 19, 0))
    code.append(orr(6, 0, 17))      # n
    code.append(addi(2, 0, 0xfa4))
    code.append(sc_ins())
    # ---- exit ----
    code.append(addi(4, 0, 0))
    code.append(addi(2, 0, 0xfa1))
    code.append(sc_ins())

    code_bytes = to_bytes(code)
    assert len(code_bytes) <= CODE_MAX, "code too long: %d" % len(code_bytes)
    blob = bytearray(BLOB_LEN)
    blob[0:len(code_bytes)] = code_bytes
    path = path_str.encode() + b"\x00"
    assert len(path) <= (BUF_OFF - PATH_OFF), "path too long"
    blob[PATH_OFF:PATH_OFF + len(path)] = path
    return bytes(blob)


def build_probe_payload(paths, V):
    """Probe several paths with open(): report [res&0xff, err] per path.
    r19 = scratch loaded once. Paths stored sequentially after code @0x200."""
    scratch_v = V + PROBE_SCRATCH_OFF
    code = []
    code += li(19, scratch_v)
    off = PROBE_CODE_MAX
    for p in paths:
        path_v = V + off
        code += li(18, path_v)
        code.append(orr(4, 18, 0))
        code.append(addi(5, 0, 0))      # flags O_RDONLY
        code.append(addi(6, 0, 0))      # mode
        code.append(addi(2, 0, 0xfa5))
        code.append(sc_ins())
        code.append(orr(16, 0, 2))
        code += report(2, 7, scratch_v)
        off += len(p.encode()) + 1
    code.append(addi(4, 0, 0))
    code.append(addi(2, 0, 0xfa1))
    code.append(sc_ins())
    code_bytes = to_bytes(code)
    assert len(code_bytes) <= PROBE_CODE_MAX, "probe code too long: %d" % len(code_bytes)
    blob = bytearray(PROBE_BLOB_LEN)
    blob[0:len(code_bytes)] = code_bytes
    off = PROBE_CODE_MAX
    for p in paths:
        pb = p.encode() + b"\x00"
        blob[off:off + len(pb)] = pb
        off += len(pb)
    assert off <= PROBE_SCRATCH_OFF, "paths overflow scratch"
    return bytes(blob)
