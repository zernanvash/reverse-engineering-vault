#!/usr/bin/env python3
import base64, socket, time

REMOTE = ("tcp.sasc.tf", 31337)

def test_builtin(name):
    code = f'babuin main()\n\tbanana x = {name}("hi")\n\toutput(string(x))\n\thoard 0\n'
    # Try also with one arg
    b64 = base64.b64encode(code.encode()).decode()
    s = socket.create_connection(REMOTE, timeout=5)
    s.settimeout(2)
    s.sendall((b64 + "\n").encode())
    time.sleep(0.8)
    data = b""
    try:
        while True:
            c = s.recv(4096)
            if not c:
                break
            data += c
    except:
        pass
    s.close()
    return data.decode(errors="ignore")

candidates = ["system", "exec", "sh", "cat", "open", "read", "write", "flag", "getFlag", "pwn", "shell", "cmd", "run", "eval2", "forage", "include", "require", "load", "import", "file", "openFile", "readFile", "secret", "hidden", "debug", "test", "help", "version", "flag", "sasc", "SASC"]

for cand in candidates:
    resp = test_builtin(cand)
    print(f"{cand}: {resp[:200]!r}")
    time.sleep(0.3)
