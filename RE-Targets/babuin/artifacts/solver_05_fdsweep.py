import socket, base64, time

def run_remote(prog, timeout=8):
    data = base64.b64encode(prog.encode()).decode()
    s = socket.create_connection(("tcp.sasc.tf", 31337), timeout=8)
    s.sendall(data.encode() + b"\n")
    s.settimeout(timeout)
    buf = b""
    try:
        while True:
            chunk = s.recv(4096)
            if not chunk: break
            buf += chunk
            if time.time() > timeout: break
    except socket.timeout:
        pass
    s.close()
    return buf

for fd in range(0, 9):
    prog = f'forage "/proc/self/fd/{fd}"\nbabuin main()\n\toutput("hi")\n\thoard 0\n'
    r = run_remote(prog)
    # interpret: "failed to open" = closed; "cyclic" = our file; parse-error = readable but unparseable; "hi" = readable+empty
    if b"failed to open file" in r:
        tag = "CLOSED"
    elif b"cyclic forage import" in r:
        tag = "OUR-FILE"
    elif b"hi" in r and b"error" not in r:
        tag = "READABLE-EMPTY"
    elif b"error" in r:
        tag = "READABLE-UNPARSEABLE"
    else:
        tag = "OTHER"
    print(f"fd {fd}: [{tag}] {r[:90]!r}")
    time.sleep(0.3)
