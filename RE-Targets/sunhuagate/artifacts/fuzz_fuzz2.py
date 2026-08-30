import os, random, subprocess, sys, signal
LD='/home/kaizo/kapersky/pwn/sunhua/static/firmware/ld-linux-x86-64.so.2'
LIB='/home/kaizo/kapersky/pwn/sunhua/static/firmware'
BIN='/home/kaizo/kapersky/pwn/sunhua/static/firmware/sunhuagate'
random.seed(1337)

SNS = [b"SHCTDDJ0000001", b"SHCGGDT0000001", b"SHCJITO1234567"]
FIELDS = { b"TDDJ": [b"ch", b"dat", b"st"], b"GGDT": [b"ts", b"ct", b"tcid", b"st", b"max_cabins"], b"JITO": [b"ts", b"tu", b"chg", b"st"] }

def rand_int():
    return random.choice([0,1,2,3,7,8,16,32,16384,16385,0x4000,0x4001,0x7fffffff,0x80000000,0xffffffff, -1,-2, 0x100000000, 99999999999999999999, 0x0e, 0o16, 0x10])

def rand_float():
    return random.choice([b"0.0", b"1.0", b"-1.0", b"1e308", b"-1e308", b"1e-308", b"nan", b"inf", b"-inf", b"1.5", b"0x1p2", b"3.4028234663852886e38"])

def make_stream(sn, devtype, nfields=3, datlen=0):
    parts = []
    fnames = FIELDS[devtype]
    body = b""
    for _ in range(nfields):
        f = random.choice(fnames)
        if f == b"dat":
            body += b"3:datl"
            ln = datlen or random.randrange(0, 40)
            for _ in range(ln):
                body += b"f" + rand_float() + b"q"
            body += b"q"
        else:
            v = rand_int()
            body += str(len(f)).encode() + b":" + f + b"i" + str(v).encode() + b"q"
    return str(len(sn)).encode() + b":" + sn + b"d" + body + b"q"

def run_payload(payloads):
    inp = b""
    # build interactive script + streams interleaved
    script = []
    for (kind, data) in payloads:
        if kind == "add":
            script.append(b"3\n" + data + b"\n")
        elif kind == "stream":
            script.append(b"6\n" + data + b"\n")
        elif kind == "resize":
            script.append(b"4\n" + data + b"\ndat\n" + str(random.randrange(0,16385)).encode() + b"\n")
        elif kind == "show":
            script.append(b"2\n" + data + b"\n")
        elif kind == "remove":
            script.append(b"5\n" + data + b"\n")
    inp = b"".join(script)
    p = subprocess.Popen([LD, '--library-path', LIB, BIN], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        out, err = p.communicate(input=inp, timeout=0.8)
        return p.returncode, None, out[-200:], err[-200:]
    except subprocess.TimeoutExpired:
        p.kill()
        p.communicate()
        return 'TIMEOUT', None, b'', b''

crashes = []
hangs = []
for i in range(150):
    sn = random.choice(SNS)
    devtype = sn[3:7]
    nops = random.randrange(1, 8)
    payloads = []
    payloads.append(("add", sn))
    for _ in range(nops):
        kind = random.choice(["stream", "stream", "show", "remove", "resize"])
        if kind == "add":
            payloads.append(("add", random.choice(SNS)))
        elif kind == "stream":
            payloads.append(("stream", make_stream(sn, devtype, random.randrange(1,4), random.randrange(0,50))))
        elif kind == "remove":
            payloads.append(("remove", sn))
        elif kind == "resize":
            payloads.append(("resize", sn))
        else:
            payloads.append(("show", sn))
    rc, hang, out, err = run_payload(payloads)
    if rc == 'TIMEOUT':
        continue
    elif rc == -11:
        crashes.append((i, rc, payloads, out, err))
        print(f"[{i}] SEGV rc={rc}")
    elif rc not in (0, -8, -6):
        crashes.append((i, rc, payloads, out, err))
        print(f"[{i}] rc={rc}")
        break
print("done. crashes:", len(crashes))
for c in crashes[:5]:
    print("CRASH", c[0], c[1], c[3][-300:], c[4][-300:])
