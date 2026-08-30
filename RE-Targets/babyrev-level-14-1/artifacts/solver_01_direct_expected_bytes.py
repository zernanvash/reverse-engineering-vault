#!/usr/bin/env python3
import sys
import subprocess
import os

def main():
    candidate_bytes = bytes([0xdc, 0xd2, 0xec, 0x89])
    assert len(candidate_bytes) == 4, "Candidate must be exactly 4 bytes"
    assert candidate_bytes == b'\xdc\xd2\xec\x89', "Candidate mismatch"

    # Forward model emulated state offsets 0x62..0x65 and 0x82..0x85
    state = bytearray(256)
    
    # FUN_00101a97 read(0, state + 0x62, 4)
    state[0x62:0x66] = candidate_bytes
    
    # Store constants dc, d2, ec, 89 into state + 0x82
    constants = [0xdc, 0xd2, 0xec, 0x89]
    reg4 = 0x82
    for c in constants:
        state[reg4] = c
        reg4 += 1
        
    assert state[0x62:0x66] == state[0x82:0x86], f"State mismatch: {state[0x62:0x66]} != {state[0x82:0x86]}"
    print("[+] Forward model assertion passed: state[0x62..0x65] == state[0x82..0x85]")

    target_binary = "/home/kaizo/challenges/pwncollege/babyrev-level-14-1"
    if not os.path.exists(target_binary):
        print(f"[-] Binary not found at {target_binary}")
        sys.exit(1)

    print(f"[+] Running target binary: {target_binary}")
    proc = subprocess.Popen([target_binary], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = proc.communicate(input=candidate_bytes)
    
    out_str = stdout.decode('utf-8', errors='replace')
    err_str = stderr.decode('utf-8', errors='replace')

    print("--- STDOUT ---")
    print(out_str)
    print("--- STDERR ---")
    print(err_str)
    
    if "CORRECT!" in out_str:
        print("[+] SUCCESS: Binary returned CORRECT!")
    else:
        print("[-] FAILURE: Binary did not return CORRECT!")
        sys.exit(1)

if __name__ == "__main__":
    main()
