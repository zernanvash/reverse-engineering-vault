# Approach 02 — Z3 Model of 8086 Input Constraints

**Slug**: z3_input_constraints
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, Z3, GNU objdump
**Flag**: `gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}`

---

## Evidence Basis

- `artifacts/disassembly.txt:0x0168-0x017a`: success requires an input length no greater than eight and an even length.
- `artifacts/disassembly.txt:0x017d-0x026c`: the validator loads eight stack-buffer bytes from `BP-0x0a` through `BP-0x03` and checks only 8-bit XOR, AND, and OR expressions against concrete byte constants.
- `artifacts/disassembly.txt:0x026e-0x02af`: success prints the fixed prefix `gaslightCTF{ch3ck_0ut_lyra-horse!!_`, the eight-byte input buffer, then `}`.
- Approach 01 proved that the dynamic validated input is required and cannot be omitted.

---

## Strategy & Implementation

1. Formulated an exact 8-bit Z3 model mapping stack buffer slots `[BP-0x0a]..[BP-0x03]` to 8-bit bitvectors `x0..x7` without artificial character bounds.
2. Encoded all 22 branch conditions from `0x0168` to `0x026c`, properly accounting for register mutations and the mandatory execution of the block at `0x01f3-0x022f` (proven by the downstream check `[BP-0x0e] == 0x51` at `0x0254`).
3. Enumerated all satisfying models in Z3: exactly 1 unique model was found: `0x32 0x51 0x59 0x39 0x30 0x48 0x36 0x46` (`b'2QY90H6F'`).
4. Implemented an independent concrete forward checker in pure Python verifying every branch instruction in sequence. All 22 checks passed.
5. Reconstructed the exact output from the 8086 string-printing sequence at `0x026e-0x02af`:
   - `0x026e`: `congrats`
   - `0x0274`: `!\n`
   - `0x027c`: `gaslight`
   - `0x0284`: `CTF{ch3c`
   - `0x028c`: `k_0ut_ly`
   - `0x0294`: `ra-horse`
   - `0x029c`: `!!_`
   - `0x02a4`: `2QY90H6F`
   - `0x02ac`: `}`

---

## Execution Command and Verification

```bash
cd /home/kaizo/reverse-engineering-vault && source /home/kaizo/reversing-env/bin/activate && python3 /home/kaizo/reverse-engineering-vault/RE-Targets/vm_css/artifacts/solver_02_z3_input_constraints.py
```

Output:
```text
[+] Source vm.html SHA-256 verified: 7fdd942d0aeece84911a01a3ca1f78d3400a8cc0090b5c9189d5a556bb29542c
[+] Memory image memory.bin SHA-256: d74eace6bcb061831920cded5869c0428f65bfba19499cf405a499ab0b9e64b0 (length: 1536 bytes)
[+] Memory strings inspected:
    0x0301 (8-byte): b'congrats'
    0x02e0 (4-byte): b'!\n\x00\x00'
    0x030a (8-byte): b'gaslight'
    0x0313 (8-byte): b'CTF{ch3c'
    0x031c (8-byte): b'k_0ut_ly'
    0x0325 (8-byte): b'ra-horse'
    0x02e5 (4-byte): b'!!_\x00'
[*] Formulating 8-bit Z3 model from 8086 disassembly (0x0168 - 0x026c)...
[+] Total satisfying models found: 1
    Model 1: 0x32 0x51 0x59 0x39 0x30 0x48 0x36 0x46 | ASCII: b'2QY90H6F'
[*] Running concrete forward checker on candidate: 3251593930483646 (b'2QY90H6F')...
[+] All 22 comparisons in concrete forward trace PASSED successfully!
[+] Full terminal output:
congrats!
gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}
[+] Reconstructed Flag: gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}

[***] SOLVE COMPLETED SUCCESSFULLY [***]
Validated Input (hex): 3251593930483646
Validated Input (raw): b'2QY90H6F'
Final Flag: gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}
```

---

## Result

- **Model Count**: 1 (Unique)
- **Validated Input**: `2QY90H6F` (Hex: `32 51 59 39 30 48 36 46`)
- **Flag**: `gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}`
- **Conclusion**: SOLVED
