import hashlib
import re
import sys

HTML_PATH = "/home/kaizo/gaslight/rev/handout/vm.html"
EXPECTED_HASH = "7fdd942d0aeece84911a01a3ca1f78d3400a8cc0090b5c9189d5a556bb29542c"
OUTPUT_BIN = "/home/kaizo/reverse-engineering-vault/RE-Targets/vm_css/artifacts/memory.bin"

def main():
    with open(HTML_PATH, "rb") as f:
        data = f.read()
    
    actual_hash = hashlib.sha256(data).hexdigest()
    print(f"File SHA256: {actual_hash}")
    if actual_hash != EXPECTED_HASH:
        print("ERROR: SHA256 mismatch!")
        sys.exit(1)
        
    text = data.decode("utf-8", errors="replace")
    
    pattern = re.compile(r"@property\s+--m(\d+)\s*\{[^}]*initial-value:\s*(\d+);", re.MULTILINE | re.DOTALL)
    matches = pattern.findall(text)
    
    if not matches:
        pattern = re.compile(r"--m(\d+)\s*:\s*(\d+)")
        matches = pattern.findall(text)
        
    print(f"Found {len(matches)} memory cell definitions.")
    
    main_size = 0x0600
    mem = bytearray(main_size)
    seen = {}
    
    for addr_str, val_str in matches:
        addr = int(addr_str)
        val = int(val_str)
        if val < 0 or val > 255:
            print(f"ERROR: Out of range byte value {val} at address {addr}")
            sys.exit(1)
        if addr in seen:
            if seen[addr] != val:
                print(f"ERROR: Duplicate conflicting address {addr}: {seen[addr]} vs {val}")
                sys.exit(1)
        seen[addr] = val
        if addr < main_size:
            mem[addr] = val

    missing = [addr for addr in range(main_size) if addr not in seen]
    if missing:
        print(f"ERROR: Missing {len(missing)} main-memory cells; first missing address: 0x{missing[0]:04x}")
        sys.exit(1)

    with open(OUTPUT_BIN, "wb") as f:
        f.write(mem)
    print(f"Wrote {len(mem)} bytes to {OUTPUT_BIN}")
    
    def read_str(start_addr):
        s = []
        curr = start_addr
        while curr < len(mem) and mem[curr] != 0:
            s.append(chr(mem[curr]))
            curr += 1
        return "".join(s)

    def print_str(start_addr, label):
        res = read_str(start_addr)
        curr = start_addr + len(res)
        hex_bytes = " ".join(f"{b:02x}" for b in mem[start_addr:curr])
        print(f"[{label}] 0x{start_addr:04x}: '{res}' (len={len(res)})")
        print(f"  Hex: {hex_bytes}")

    print_str(0x02ea, "Prompt Part 1")
    print_str(0x02f3, "Prompt Part 2")
    print_str(0x02fc, "Prompt Part 3")
    print_str(0x0301, "Success Text (congrats)")
    print_str(0x030a, "Flag Prefix (gaslight)")
    print_str(0x0313, "Flag Part 1 (CTF{ch3c)")
    print_str(0x031c, "Flag Part 2 (k_0ut_ly)")
    print_str(0x0325, "Flag Part 3 (ra-horse)")
    print_str(0x032e, "Failure Text (nope :(\\n)")

    p1 = read_str(0x030a)
    p2 = read_str(0x0313)
    p3 = read_str(0x031c)
    p4 = read_str(0x0325)
    static_prefix = f"{p1}{p2}{p3}{p4}!!_"
    print(f"\nStatic Flag Prefix: {static_prefix} (len={len(static_prefix)})")
    print("Complete output requires the validated 8-byte input and a trailing '}'.")

if __name__ == "__main__":
    main()
