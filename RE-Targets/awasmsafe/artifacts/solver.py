#!/usr/bin/env python3
import base64
import re
import struct

def parse_wat_string(s):
    res = bytearray()
    i = 0
    while i < len(s):
        if s[i] == '\\':
            if s[i+1] == '\\':
                res.append(ord('\\'))
                i += 2
            elif s[i+1] == '"':
                res.append(ord('"'))
                i += 2
            elif s[i+1] == 'n':
                res.append(10)
                i += 2
            elif s[i+1] == 't':
                res.append(9)
                i += 2
            else:
                res.append(int(s[i+1:i+3], 16))
                i += 3
        else:
            res.append(ord(s[i]))
            i += 1
    return bytes(res)

def h(d, s):
    r = bytearray(base64.b64decode(s))
    for i in range(len(d)):
        r[i % len(r)] = (r[i % len(r)] + ord(d[i])) & 0xFF
    return bytes(r)

def rc4_decrypt(key, data):
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) % 256
        S[i], S[j] = S[j], S[i]
    
    i = 0
    j = 0
    res = bytearray()
    for byte in data:
        i = (i + 1) % 256
        j = (j + S[i]) % 256
        S[i], S[j] = S[j], S[i]
        t = (S[i] + S[j]) % 256
        keystream_byte = S[t]
        res.append(byte ^ keystream_byte)
    return bytes(res)

def solve():
    wat_path = 'RE-Targets/awasmsafe/artifacts/challenge.wat'
    html_path = 'RE-Targets/awasmsafe/app_extracted/safe.html'

    with open(wat_path, 'r') as f:
        wat = f.read()

    mem = bytearray(100000)
    for m in re.finditer(r'\(data \(\;\d+\;\) \(i32\.const (\d+)\)\s*\"((?:[^\"]|\\\\\")*)\"\)', wat, re.DOTALL):
        offset = int(m.group(1))
        data = parse_wat_string(m.group(2))
        mem[offset:offset+len(data)] = data

    d_495 = struct.unpack('<i', mem[65600 + 495*4 : 65600 + 496*4])[0]

    def f_d():
        nonlocal d_495
        a = (d_495 * 268455851) & 0xFFFFFFFF
        d_495 = a
        b = (d_495 + 1083430591) & 0xFFFFFFFF
        d_495 = b
        c = (d_495 >> 1) & 0xFFFFFFFF
        d_495 = c
        return c & 0xFF

    def f_e(a, b, c):
        g = a & 3
        if g == 0: return (b + c) & 255
        if g == 1: return (b - c) & 255
        if g == 2: return (b ^ c) & 255
        if g == 3: return ((b << 2) + c) & 255
        return 255

    for i in range(16):
        b = f_d()
        c = mem[67280 + i]
        d = f_d()
        e = f_e(b, c, d)
        mem[67280 + i] = e

    with open(html_path, 'r') as f:
        html = f.read()

    scripts = re.findall(r'<script>(.*?)</script>', html, re.DOTALL)
    script1_text = scripts[1]

    csp_match = re.search(r'Content-Security-Policy.*?sha256-([A-Za-z0-9+/=]+)', html)
    if csp_match:
        b64_str = csp_match.group(1)
    else:
        b64_str = 'dAGJouinpWbqI1B27q4/8LtnTllUNAwAf5fN6D28WCU='

    rc4_key = h(script1_text, b64_str)

    # 54 Chromium environment fingerprint lengths
    eval_results = [
        14, 20, 17, 5, 15, 14, 14, 14, 14, 29, 31, 24, 35, 31, 28, 32, 33, 37, 40,
        35, 35, 15, 15, 18, 41, 48, 45, 46, 27, 39, 36, 35, 37, 36, 43, 40, 40, 35,
        33, 37, 49, 20, 36, 29, 36, 35, 40, 41, 46, 33, 41, 38, 45, 39
    ]

    for a3 in range(54):
        prev = mem[67572 + ((a3 + 7) % 8)]
        ev = eval_results[a3]
        n = (prev + ev) & 255
        mem[67572 + (a3 % 8)] ^= n

    target36 = bytearray(mem[67536:67572])
    for a2 in range(36):
        target36[a2] ^= mem[67572 + (a2 % 8)]

    # In check_flag (f_j): d_495 = len('(typeof global)') in Chromium = 9
    d_495 = 9
    for i in range(36):
        g = f_d()
        target36[i] ^= g

    flag = rc4_decrypt(rc4_key, target36).decode('ascii')
    print(f"[+] Flag found: {flag}")
    return flag

if __name__ == '__main__':
    solve()
