#!/usr/bin/env python3
import subprocess, sys, time, os
from pwn import *

# ---- runner abstraction ----
class LocalRun:
    def __init__(self, fw="/home/kaizo/kapersky/pwn/sunhua/static/firmware"):
        self.p = subprocess.Popen(
            [fw+"/ld-linux-x86-64.so.2", "--library-path", fw, fw+"/sunhuagate"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    def send(self, b): self.p.stdin.write(b); self.p.stdin.flush()
    def recv(self, timeout=2):
        import select
        r,_,_ = select.select([self.p.stdout], [], [], timeout)
        if r:
            try: return self.p.stdout.read1(65536)
            except: return b""
        return b""
    def recvuntil(self, delim, timeout=3):
        buf = b""
        end = time.time()+timeout
        while time.time()<end:
            c = self.recv(0.2)
            if not c: continue
            buf += c
            if delim in buf: return buf
        return buf
    def close(self):
        try: self.p.kill()
        except: pass

class RemoteRun:
    def __init__(self, host="tcp.sasc.tf", port=6767):
        self.io = remote(host, port, timeout=10)
    def send(self, b): self.io.send(b)
    def recv(self, timeout=2):
        try: return self.io.recv(timeout=timeout)
        except EOFError: return b"<EOF>"
        except: return b""
    def recvuntil(self, delim, timeout=3):
        try: return self.io.recvuntil(delim, timeout=timeout)
        except: return self.recv(timeout)
    def close(self): self.io.close()

def _s(r,b): r.send(b); return None
def drain(r, t=0.5):
    buf=b""
    end=time.time()+t
    while time.time()<end:
        c=r.recv(0.15)
        if not c: continue
        buf+=c
        if b"<EOF>" in c: break
    return buf

# ---- scenario library ----
SN1=b"SHCTDDJ0000001"; SN2=b"SHCJITO0000001"; SN3=b"SHCGGDT0000001"

SCENARIOS = {
 "banner": lambda r: drain(r, 0.8),
 "add_tddj": lambda r: (_s(r,b"3\n"+SN1+b"\n") or drain(r,0.5)),
 "add_jito": lambda r: (_s(r,b"3\n"+SN2+b"\n") or drain(r,0.5)),
 "add_ggdt": lambda r: (_s(r,b"3\n"+SN3+b"\n") or drain(r,0.5)),
 "list0": lambda r: (_s(r,b"1\n") or drain(r,0.5)),
 "show_tddj": lambda r: (_s(r,b"2\n"+SN1+b"\n") or drain(r,0.5)),
 "show_jito": lambda r: (_s(r,b"2\n"+SN2+b"\n") or drain(r,0.5)),
 "show_ggdt": lambda r: (_s(r,b"2\n"+SN3+b"\n") or drain(r,0.5)),
 "del_tddj": lambda r: (_s(r,b"5\n"+SN1+b"\n") or drain(r,0.5)),
 "del_missing": lambda r: (_s(r,b"5\nSHCNOPE0000001\n") or drain(r,0.5)),
 "show_missing": lambda r: (_s(r,b"2\nSHCNOPE0000001\n") or drain(r,0.5)),
 "add_dup": lambda r: (_s(r,b"3\n"+SN1+b"\n3\n"+SN1+b"\n") or drain(r,0.5)),
 "edit_badfield": lambda r: (_s(r,b"4\n"+SN1+b"\nzzz\n") or drain(r,0.5)),
 "stream_tddj_empty": lambda r: (_s(r,b"6\n"+SN1+b"dq\n") or drain(r,0.5)),
 "stream_tddj_dat": lambda r: (_s(r,b"6\n"+SN1+b"d2:dat4:2000q\n") or drain(r,0.5)),
 "stream_jito_tu_ok": lambda r: (_s(r,b"6\n"+SN2+b"d2:tu1:5q\n") or drain(r,0.5)),
 "stream_unknown": lambda r: (_s(r,b"6\n"+SN1+b"d5:zzzzzq\n") or drain(r,0.5)),
 "stream_bad_sn": lambda r: (_s(r,b"6\nSHCNOPE0000001dq\n") or drain(r,0.5)),
 "menu_junk": lambda r: (_s(r,b"7\n") or drain(r,0.5)),
 "menu_zero": lambda r: (_s(r,b"0\n") or drain(r,0.5)),
}

def run_all():
    results={}
    for name, fn in SCENARIOS.items():
        local=LocalRun(); rem=RemoteRun()
        lo=fn(local); lo2=drain(local,0.4); lout=(lo or b"")+(lo2 or b"")
        ro=fn(rem); ro2=drain(rem,0.4); rout=(ro or b"")+(ro2 or b"")
        # normalize <EOF> markers differences
        lout=lout.replace(b"<EOF>",b""); rout=rout.replace(b"<EOF>",b"")
        results[name]=(lout,rout)
        local.close(); rem.close()
        mark = "SAME" if lout==rout else "DIFF"
        print(f"[{mark}] {name}  local={len(lout)}B remote={len(rout)}B")
        if lout!=rout:
            import difflib
            print("  LOCAL :", repr(lout[:400]))
            print("  REMOTE:", repr(rout[:400]))
    return results

if __name__=="__main__":
    run_all()
