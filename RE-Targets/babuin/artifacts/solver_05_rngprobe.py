import socket, base64, time, random

def run_local(prog):
    import subprocess, tempfile, os
    with tempfile.NamedTemporaryFile(suffix=".bbn", delete=False) as f:
        f.write(prog.encode()); path = f.name
    r = subprocess.run(["/tmp/bbuild/babuin_src_static", path], capture_output=True, timeout=5)
    os.unlink(path)
    return r.stdout + r.stderr

def run_remote(prog, timeout=8):
    payload = prog
    data = base64.b64encode(payload.encode()).decode()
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

progs = {
  "random1": 'babuin main()\n\toutput(random())\n\thoard 0\n',
  "random2": 'babuin main()\n\toutput(random())\n\toutput(random())\n\thoard 0\n',
  "seedthenrand": 'babuin main()\n\tseed(1)\n\toutput(random())\n\thoard 0\n',
  "split_empty": 'babuin main()\n\toutput(split("abc", ""))\n\thoard 0\n',
  "split_comma": 'babuin main()\n\toutput(split("a,b,c", ","))\n\thoard 0\n',
  "rotate5": 'babuin main()\n\toutput(rotate("abcdef", 5))\n\thoard 0\n',
  "sort_mixed": 'babuin main()\n\toutput(sort([3, 1, 2]))\n\thoard 0\n',
  "intmax": 'babuin main()\n\toutput(int("9223372036854775807"))\n\thoard 0\n',
  "eval1": 'babuin main()\n\toutput(eval("1+1"))\n\thoard 0\n',
  "type_arr": 'babuin main()\n\toutput(type([1,2]))\n\thoard 0\n',
  "hash_empty": 'babuin main()\n\toutput(hash(""))\n\thoard 0\n',
  "array_fmt": 'babuin main()\n\toutput([1, "x", [2]])\n\thoard 0\n',
  "ord127": 'babuin main()\n\toutput(ord(chr(127)))\n\thoard 0\n',
  "fmt_float": 'babuin main()\n\toutput(string(1.5))\n\thoard 0\n',
  "nested_comp": 'babuin main()\n\toutput([x + 1 for x in [1,2,3]])\n\thoard 0\n',
}
for name, prog in progs.items():
    loc = run_local(prog)
    rem = run_remote(prog)
    same = "SAME" if loc == rem else "***DIFF***"
    print(f"[{same}] {name}\n    local : {loc[:110]!r}\n    remote: {rem[:110]!r}")
    time.sleep(0.5)
