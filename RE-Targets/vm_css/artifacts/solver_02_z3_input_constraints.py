#!/usr/bin/env python3
"""
Solver and Concrete Forward Checker for vm_css (Approach 02: z3_input_constraints)
Target: /home/kaizo/gaslight/rev/handout/vm.html
Binary Image: /home/kaizo/reverse-engineering-vault/RE-Targets/vm_css/artifacts/memory.bin
"""

import hashlib
import sys
from z3 import BitVec, Solver, sat, Or

def verify_source_integrity():
    vm_html_path = "/home/kaizo/gaslight/rev/handout/vm.html"
    mem_bin_path = "/home/kaizo/reverse-engineering-vault/RE-Targets/vm_css/artifacts/memory.bin"
    
    with open(vm_html_path, "rb") as f:
        html_hash = hashlib.sha256(f.read()).hexdigest()
    expected_html_hash = "7fdd942d0aeece84911a01a3ca1f78d3400a8cc0090b5c9189d5a556bb29542c"
    assert html_hash == expected_html_hash, f"HTML hash mismatch: {html_hash} != {expected_html_hash}"
    print(f"[+] Source vm.html SHA-256 verified: {html_hash}")

    with open(mem_bin_path, "rb") as f:
        mem_data = f.read()
    mem_hash = hashlib.sha256(mem_data).hexdigest()
    print(f"[+] Memory image memory.bin SHA-256: {mem_hash} (length: {len(mem_data)} bytes)")
    return mem_data

def inspect_memory_strings(mem_data):
    def read_str(addr, length):
        return mem_data[addr:addr+length]

    s_congrats = read_str(0x0301, 8)  # 0x0301: 'congrats'
    s_nl1      = read_str(0x02e0, 4)  # 0x02e0: '!\n\x00...'
    s_gaslight = read_str(0x030a, 8)  # 0x030a: 'gaslight'
    s_ctf      = read_str(0x0313, 8)  # 0x0313: 'CTF{ch3c'
    s_k0ut     = read_str(0x031c, 8)  # 0x031c: 'k_0ut_ly'
    s_rahorse  = read_str(0x0325, 8)  # 0x0325: 'ra-horse'
    s_bangs    = read_str(0x02e5, 4)  # 0x02e5: '!!_\x00'

    print(f"[+] Memory strings inspected:")
    print(f"    0x0301 (8-byte): {s_congrats}")
    print(f"    0x02e0 (4-byte): {s_nl1}")
    print(f"    0x030a (8-byte): {s_gaslight}")
    print(f"    0x0313 (8-byte): {s_ctf}")
    print(f"    0x031c (8-byte): {s_k0ut}")
    print(f"    0x0325 (8-byte): {s_rahorse}")
    print(f"    0x02e5 (4-byte): {s_bangs}")

    return {
        "congrats": s_congrats,
        "nl1": s_nl1,
        "gaslight": s_gaslight,
        "ctf": s_ctf,
        "k0ut": s_k0ut,
        "rahorse": s_rahorse,
        "bangs": s_bangs,
    }

def solve_z3_constraints():
    print("[*] Formulating 8-bit Z3 model from 8086 disassembly (0x0168 - 0x026c)...")
    
    # 8-bit unsigned input variables: x0..x7
    # Mapping to stack slots:
    # x0 = [BP-0x0a]
    # x1 = [BP-0x09]
    # x2 = [BP-0x08]
    # x3 = [BP-0x07]
    # x4 = [BP-0x06]
    # x5 = [BP-0x05]
    # x6 = [BP-0x04]
    # x7 = [BP-0x03]
    x0 = BitVec('x0', 8)
    x1 = BitVec('x1', 8)
    x2 = BitVec('x2', 8)
    x3 = BitVec('x3', 8)
    x4 = BitVec('x4', 8)
    x5 = BitVec('x5', 8)
    x6 = BitVec('x6', 8)
    x7 = BitVec('x7', 8)

    solver = Solver()

    # Constraints derived strictly from disassembly:
    # 0x0183-0x018b: DL=x6, AH=x2 => x6 ^ x2 == 0x6f
    solver.add(x6 ^ x2 == 0x6f)

    # 0x018e: DH=x3; 0x0191: CL=x7
    # 0x0194-0x0198: test %cl, %dh => x3 & x7 == 0x00
    solver.add(x3 & x7 == 0x00)

    # 0x019b-0x01a3: x3 | x7 == 0x7f
    solver.add(x3 | x7 == 0x7f)

    # 0x01a6-0x01ae: x6 | x3 == 0x3f
    solver.add(x6 | x3 == 0x3f)

    # 0x01b1: CH=x1; 0x01b4: BL=x5
    # 0x01b7-0x01bf: x1 & x5 == 0x40
    solver.add(x1 & x5 == 0x40)

    # 0x01c2-0x01ca: x2 ^ x5 == 0x11
    solver.add(x2 ^ x5 == 0x11)

    # 0x01cd-0x01d5: x2 ^ x1 == 0x08
    solver.add(x2 ^ x1 == 0x08)

    # 0x01d8: AL=x4
    # 0x01db-0x01e4: x1 & x4 == 0x10
    solver.add(x1 & x4 == 0x10)

    # 0x01e7-0x01f1: temp = (x2 & x1). At 0x0254, temp == 0x51 is required.
    # Therefore, x2 & x1 == 0x51 must hold for any success execution path.
    solver.add(x2 & x1 == 0x51)

    # Inside block 0x01f3 - 0x022f (executed when temp == 0x51):
    # 0x01f3-0x01fb: x6 ^ x0 == 0x04
    solver.add(x6 ^ x0 == 0x04)

    # 0x01fd-0x0204: x7 | x4 == 0x76
    solver.add(x7 | x4 == 0x76)

    # 0x0206-0x020f: x2 | x7 == 0x5f
    solver.add(x2 | x7 == 0x5f)

    # 0x0212-0x021b: x3 | x4 == 0x39
    solver.add(x3 | x4 == 0x39)

    # 0x021e-0x0225: x5 ^ x3 == 0x71 (mutates BL to x5 ^ x3)
    solver.add(x5 ^ x3 == 0x71)

    # 0x0228-0x022f: x1 & x6 == 0x10 (mutates CH to x1 & x6)
    solver.add(x1 & x6 == 0x10)

    # Continuing at 0x0232:
    # 0x0232-0x0239: x7 ^ x4 == 0x76 (mutates CL to x7 ^ x4)
    solver.add(x7 ^ x4 == 0x76)

    # 0x023c: CL = x0; 0x023f: CH = x3
    # 0x0241-0x0248: x3 & x0 == 0x30
    solver.add(x3 & x0 == 0x30)

    # 0x024b-0x0252: x2 ^ x4 == 0x69
    solver.add(x2 ^ x4 == 0x69)

    # 0x0254-0x0258: [BP-0x0e] == 0x51 (already added as x2 & x1 == 0x51)

    # 0x025a-0x025f: x2 | x4 == 0x79
    solver.add(x2 | x4 == 0x79)

    # 0x0261-0x0265: x4 ^ x0 == 0x02 (since CL=x0, AL=x4)
    solver.add(x4 ^ x0 == 0x02)

    # 0x0267-0x026c: x6 ^ x3 == 0x0f (since DH=x3, DL=x6)
    solver.add(x6 ^ x3 == 0x0f)

    # Enumerate all models to check uniqueness
    models = []
    while solver.check() == sat:
        m = solver.model()
        sol = [m[v].as_long() for v in [x0, x1, x2, x3, x4, x5, x6, x7]]
        models.append(sol)
        # Block this specific solution
        solver.add(Or([v != m[v] for v in [x0, x1, x2, x3, x4, x5, x6, x7]]))

    print(f"[+] Total satisfying models found: {len(models)}")
    for idx, sol in enumerate(models):
        hex_str = " ".join(f"0x{b:02x}" for b in sol)
        raw_bytes = bytes(sol)
        print(f"    Model {idx+1}: {hex_str} | ASCII: {repr(raw_bytes)}")
    
    assert len(models) == 1, f"Expected exactly 1 unique model, got {len(models)}"
    return bytes(models[0])

def concrete_forward_checker(candidate_bytes):
    """
    Independently forward-evaluates every 8086 instruction and check in order.
    Fails loudly with AssertionError if any comparison deviates.
    """
    print(f"[*] Running concrete forward checker on candidate: {candidate_bytes.hex()} ({candidate_bytes})...")
    assert len(candidate_bytes) == 8, f"Candidate length must be 8, got {len(candidate_bytes)}"

    x0, x1, x2, x3, x4, x5, x6, x7 = candidate_bytes

    # Track 8086 register state:
    # 0x017d: mov -0x4(%bp), %dl
    dl = x6
    # 0x0180: mov -0x8(%bp), %ah
    ah = x2
    # 0x0183-0x0187: mov %dl, %al; xor %ah, %al; cmp $0x6f, %al
    al = dl ^ ah
    assert al == 0x6f, f"Check 0x0187 failed: x6 ^ x2 = 0x{al:02x} != 0x6f"

    # 0x018e: mov -0x7(%bp), %dh
    dh = x3
    # 0x0191: mov -0x3(%bp), %cl
    cl = x7
    # 0x0194: test %cl, %dh
    assert (cl & dh) == 0, f"Check 0x0194 failed: x7 & x3 = 0x{cl & dh:02x} != 0"

    # 0x019b-0x019f: mov %dh, %al; or %cl, %al; cmp $0x7f, %al
    al = dh | cl
    assert al == 0x7f, f"Check 0x019f failed: x3 | x7 = 0x{al:02x} != 0x7f"

    # 0x01a6-0x01aa: mov %dl, %al; or %dh, %al; cmp $0x3f, %al
    al = dl | dh
    assert al == 0x3f, f"Check 0x01aa failed: x6 | x3 = 0x{al:02x} != 0x3f"

    # 0x01b1: mov -0x9(%bp), %ch
    ch = x1
    # 0x01b4: mov -0x5(%bp), %bl
    bl = x5
    # 0x01b7-0x01bb: mov %ch, %al; and %bl, %al; cmp $0x40, %al
    al = ch & bl
    assert al == 0x40, f"Check 0x01bb failed: x1 & x5 = 0x{al:02x} != 0x40"

    # 0x01c2-0x01c6: mov %ah, %al; xor %bl, %al; cmp $0x11, %al
    al = ah ^ bl
    assert al == 0x11, f"Check 0x01c6 failed: x2 ^ x5 = 0x{al:02x} != 0x11"

    # 0x01cd-0x01d1: mov %ah, %al; xor %ch, %al; cmp $0x8, %al
    al = ah ^ ch
    assert al == 0x08, f"Check 0x01d1 failed: x2 ^ x1 = 0x{al:02x} != 0x08"

    # 0x01d8: mov -0x6(%bp), %al
    al = x4
    # 0x01db-0x01df: mov %ch, %bh; and %al, %bh; cmp $0x10, %bh
    bh = ch & al
    assert bh == 0x10, f"Check 0x01df failed: x1 & x4 = 0x{bh:02x} != 0x10"

    # 0x01e7-0x01eb: mov %ah, %bh; and %ch, %bh; mov %bh, -0xe(%bp)
    bh = ah & ch
    temp_e = bh
    # 0x01ee: cmp $0x51, %bh
    assert bh == 0x51, f"Check 0x01ee failed: x2 & x1 = 0x{bh:02x} != 0x51"

    # 0x01f3-0x01f8: mov %dl, %bh; xor -0xa(%bp), %bh; cmp $0x4, %bh
    bh = dl ^ x0
    assert bh == 0x04, f"Check 0x01f8 failed: x6 ^ x0 = 0x{bh:02x} != 0x04"

    # 0x01fd-0x0201: mov %cl, %bh; or %al, %bh; cmp $0x76, %bh
    bh = cl | al
    assert bh == 0x76, f"Check 0x0201 failed: x7 | x4 = 0x{bh:02x} != 0x76"

    # 0x0206-0x020a: mov %ah, %bh; or %cl, %bh; cmp $0x5f, %bh
    bh = ah | cl
    assert bh == 0x5f, f"Check 0x020a failed: x2 | x7 = 0x{bh:02x} != 0x5f"

    # 0x0212-0x0216: mov %dh, %bh; or %al, %bh; cmp $0x39, %bh
    bh = dh | al
    assert bh == 0x39, f"Check 0x0216 failed: x3 | x4 = 0x{bh:02x} != 0x39"

    # 0x021e-0x0220: xor %dh, %bl; cmp $0x71, %bl
    bl = bl ^ dh
    assert bl == 0x71, f"Check 0x0220 failed: x5 ^ x3 = 0x{bl:02x} != 0x71"

    # 0x0228-0x022a: and %dl, %ch; cmp $0x10, %ch
    ch = ch & dl
    assert ch == 0x10, f"Check 0x022a failed: x1 & x6 = 0x{ch:02x} != 0x10"

    # 0x0232-0x0234: xor %al, %cl; cmp $0x76, %cl
    cl = cl ^ al
    assert cl == 0x76, f"Check 0x0234 failed: x7 ^ x4 = 0x{cl:02x} != 0x76"

    # 0x023c: mov -0xa(%bp), %cl
    cl = x0
    # 0x023f-0x0243: mov %dh, %ch; and %cl, %ch; cmp $0x30, %ch
    ch = dh & cl
    assert ch == 0x30, f"Check 0x0243 failed: x3 & x0 = 0x{ch:02x} != 0x30"

    # 0x024b-0x024f: mov %ah, %ch; xor %al, %ch; cmp $0x69, %ch
    ch = ah ^ al
    assert ch == 0x69, f"Check 0x024f failed: x2 ^ x4 = 0x{ch:02x} != 0x69"

    # 0x0254: cmpb $0x51, -0xe(%bp)
    assert temp_e == 0x51, f"Check 0x0254 failed: temp_e = 0x{temp_e:02x} != 0x51"

    # 0x025a-0x025c: or %al, %ah; cmp $0x79, %ah
    ah = ah | al
    assert ah == 0x79, f"Check 0x025c failed: x2 | x4 = 0x{ah:02x} != 0x79"

    # 0x0261-0x0263: xor %cl, %al; cmp $0x2, %al
    al = al ^ cl
    assert al == 0x02, f"Check 0x0263 failed: x4 ^ x0 = 0x{al:02x} != 0x02"

    # 0x0267-0x0269: xor %dh, %dl; cmp $0xf, %dl
    dl = dl ^ dh
    assert dl == 0x0f, f"Check 0x0269 failed: x6 ^ x3 = 0x{dl:02x} != 0x0f"

    print("[+] All 22 comparisons in concrete forward trace PASSED successfully!")
    return True

def reconstruct_success_output(mem_strings, validated_input_bytes):
    # Success path sequence from disassembly:
    # 0x026e: push 0x0301 ('congrats') -> call *0x33c
    # 0x0274: push 0x02e0 ('!\n')      -> call *0x33e
    # 0x027c: push 0x030a ('gaslight') -> call *0x33c
    # 0x0284: push 0x0313 ('CTF{ch3c') -> call *0x33c
    # 0x028c: push 0x031c ('k_0ut_ly') -> call *0x33c
    # 0x0294: push 0x0325 ('ra-horse') -> call *0x33c
    # 0x029c: push 0x02e5 ('!!_')      -> call *0x33e
    # 0x02a4: push [BP-0x0a] (8 bytes) -> call *0x33c
    # 0x02ac: push 0x7d ('}')          -> call *0x340

    congrats_part = mem_strings["congrats"].rstrip(b'\x00').decode('latin1')
    nl1_part      = mem_strings["nl1"].rstrip(b'\x00').decode('latin1')
    gaslight_part = mem_strings["gaslight"].rstrip(b'\x00').decode('latin1')
    ctf_part      = mem_strings["ctf"].rstrip(b'\x00').decode('latin1')
    k0ut_part     = mem_strings["k0ut"].rstrip(b'\x00').decode('latin1')
    rahorse_part  = mem_strings["rahorse"].rstrip(b'\x00').decode('latin1')
    bangs_part    = mem_strings["bangs"].rstrip(b'\x00').decode('latin1')
    input_part    = validated_input_bytes.decode('latin1')
    closing_brace = "}"

    full_output = (
        congrats_part + nl1_part +
        gaslight_part + ctf_part + k0ut_part + rahorse_part + bangs_part +
        input_part + closing_brace
    )
    
    flag = gaslight_part + ctf_part + k0ut_part + rahorse_part + bangs_part + input_part + closing_brace

    print(f"[+] Full terminal output:\n{full_output}")
    print(f"[+] Reconstructed Flag: {flag}")
    return flag

def main():
    mem_data = verify_source_integrity()
    mem_strings = inspect_memory_strings(mem_data)
    validated_input = solve_z3_constraints()
    concrete_forward_checker(validated_input)
    flag = reconstruct_success_output(mem_strings, validated_input)
    print(f"\n[***] SOLVE COMPLETED SUCCESSFULLY [***]")
    print(f"Validated Input (hex): {validated_input.hex()}")
    print(f"Validated Input (raw): {validated_input}")
    print(f"Final Flag: {flag}")

if __name__ == "__main__":
    main()
