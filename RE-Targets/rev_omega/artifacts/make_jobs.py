#!/usr/bin/env python3
"""
make_jobs.py — driver: builds extended PRX jobs for rev_omega (l3akCTF).

  make_job(sample, L, path_str, out):
    - compute pad1 length, payload vaddr V = 0x4013a0 + len(pad1)
      (appended bytes start at vaddr 0x401000 + (file_size - seg2_foff))
    - build payload, forge tag' via length extension
    - write header (entry=V, tag=tag') + extended body
"""
import hashlib
import os
import sys

from vm_asm import to_bytes
from forge_lenext import forge, length_extend
from payload import build_payload, build_probe_payload

SECRET_LOCAL = bytes.fromhex("00112233445566778899aabbccddeeff")
BASE = "/home/kaizo/reverse-engineering-vault/RE-Targets/rev_omega/artifacts/"


def seg2_foff_size(data):
    """seg2 = second descriptor; returns (foff, vaddr, file_size)."""
    assert data[:4] == b"PRX\0"
    foff, vaddr, fsz, msz = [int.from_bytes(data[0x30 + 16 + j:0x30 + 16 + j + 4], "little")
                             for j in (0, 4, 8, 12)]
    if fsz == 0xffffffff:
        fsz = len(data) - foff
    return foff, vaddr, fsz


def make_job(sample_path, L, path_str, out_path, verbose=True, diag=False):
    data = open(sample_path, "rb").read()
    foff, vaddr, _ = seg2_foff_size(data)
    body = data[0x30:]
    B = len(body)

    # probe: length extension padding size for (L + B) bytes
    _, pad1 = length_extend(data[0x10:0x30], L + B, b"")
    appended_v = vaddr + (len(data) - foff)         # vaddr of first appended byte
    raw_v = appended_v + len(pad1)                  # vaddr right after pad1
    # VM fetches 4-byte words: code MUST start 4-byte aligned
    V = (raw_v + 3) & ~3
    gap = V - raw_v
    payload = build_payload(path_str, V, diag=diag)

    tag = data[0x10:0x30]
    # gap bytes are part of the extended message: continuation = gap + payload
    new_tag, pad1 = length_extend(tag, L + B, b"\x00" * gap + payload)

    header = bytearray(data[:0x30])
    header[0x08:0x0c] = V.to_bytes(4, "little")   # entry = payload vaddr
    header[0x10:0x30] = new_tag
    out = bytes(header) + body + pad1 + b"\x00" * gap + payload
    open(out_path, "wb").write(out)

    info = {
        "sample": sample_path, "L": L, "B": B, "pad1": len(pad1),
        "gap": gap, "payload": len(payload), "V": V, "tag'": new_tag.hex(),
        "out": out_path,
    }
    if verbose:
        print("make_job:", info)
    return out, info


def local_check(job_bytes, path_str):
    """Invariance: sha256(SECRET + body + pad1 + payload) == tag'."""
    body = job_bytes[0x30:]
    tag = job_bytes[0x10:0x30]
    # recompute pad1 boundary: original body length = len(body) - pad1 - payload_len
    # instead: re-derive from the original sample
    return hashlib.sha256(SECRET_LOCAL + body).digest() == tag


def make_probe_job(sample_path, L, paths, out_path, verbose=True):
    """Job whose payload opens several paths and reports [res&0xff, err] each."""
    data = open(sample_path, "rb").read()
    foff, vaddr, _ = seg2_foff_size(data)
    body = data[0x30:]
    B = len(body)
    _, pad1 = length_extend(data[0x10:0x30], L + B, b"")
    appended_v = vaddr + (len(data) - foff)
    raw_v = appended_v + len(pad1)
    V = (raw_v + 3) & ~3
    gap = V - raw_v
    payload = build_probe_payload(paths, V)
    tag = data[0x10:0x30]
    new_tag, pad1 = length_extend(tag, L + B, b"\x00" * gap + payload)
    header = bytearray(data[:0x30])
    header[0x08:0x0c] = V.to_bytes(4, "little")
    header[0x10:0x30] = new_tag
    out = bytes(header) + body + pad1 + b"\x00" * gap + payload
    open(out_path, "wb").write(out)
    if verbose:
        print("make_probe_job:", {"V": V, "gap": gap, "paths": paths, "out": out_path})
    return out


def main():
    os.makedirs("/tmp/opencode", exist_ok=True)
    flagfile = "/tmp/opencode/flag.txt"
    if not os.path.exists(flagfile):
        open(flagfile, "w").write("LOCAL_TEST_FLAG_12345\n")

    # Local job (L=16, test path)
    out, info = make_job(BASE + "echo.local.prx", 16, flagfile, BASE + "job_flag_local.prx")
    ok = local_check(out, flagfile)
    print("local invariance sha256(sec+body')==tag':", ok)
    assert ok

    # Local diagnostic job: L=16, test path, syscall result reporting
    make_job(BASE + "echo.local.prx", 16, flagfile, BASE + "job_flag_local_diag.prx", diag=True)

    # Remote job (L=16 first, then L=1..64 brute-force candidates)
    make_job(BASE + "echo.remote.prx", 16, "/challenge/flag.txt", BASE + "job_flag_remote.prx")
    for L in range(1, 65):
        make_job(BASE + "echo.remote.prx", L, "/challenge/flag.txt",
                 BASE + "job_flag_remote_L%02d.prx" % L, verbose=False)
    print("remote candidates 1..64 written")
    # Diagnostic remote job (L=15): reports syscall results
    make_job(BASE + "echo.remote.prx", 15, "/challenge/flag.txt",
             BASE + "job_flag_remote_L15_diag.prx", diag=True)
    print("diag L15 written")
    # Path probe jobs: local sanity + remote candidate paths
    local_paths = ["/tmp/opencode/flag.txt", "/tmp/opencode/nonexistent", "/tmp/opencode/", "/"]
    make_probe_job(BASE + "echo.local.prx", 16, local_paths, BASE + "probe_local.prx")
    remote_paths = [
        "/challenge/flag.txt", "/challenge/flag", "/flag.txt", "/flag",
        "/challenge/", "/", "/tmp/flag.txt", "/home/ctf/flag.txt",
    ]
    make_probe_job(BASE + "echo.remote.prx", 15, remote_paths, BASE + "probe_remote.prx")
    print("probe jobs written")
    # Round 2: control read + CWD/relative candidates
    remote_paths2 = [
        "/etc/passwd", "/proc/self/cwd/flag.txt", "/proc/self/cwd/flag",
        "flag.txt", "./flag.txt", "../flag.txt", "/tmp/flag", "/home/ctf/flag",
    ]
    make_probe_job(BASE + "echo.remote.prx", 15, remote_paths2, BASE + "probe_remote2.prx")
    print("probe2 job written")
    print("ALL DONE")


if __name__ == "__main__":
    main()
