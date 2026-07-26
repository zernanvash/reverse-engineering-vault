---
target: cinder
sha256: 2e712263fe77b267f5d311111b0c4d5526bba13a265caf9a0a6ebd8fc0b1fa13
format: ELF64
arch: ARM64 (aarch64)
bits: 64
endian: little
entry: 0x100d40
stripped: true
protections:
  pie: true
  nx: true
  canary: true
  relro: full
entropy_status: normal
logic_type: vm
confidence: high
status: solved
flag: "HTB{c1nd3r_3ng1n3_unw0und}"
---

### 2026-07-25 — Initial Triage & Decompilation

Evidence:
- ELF64 ARM64 binary `cinder` from Hack The Box (`the_cinder_engine`).
- Ghidra decompilation reveals custom bytecode interpreter VM at `FUN_00100880`.
- Reads stdin into buffer up to 4096 bytes via opcode `0xe0` (`IN_BYTE`).
- Embedded ROM bytecode table located at `DAT_00100e80` (length `0x131e` = 4894 bytes).
- 4-byte instruction format: `[byte0, byte1, byte2, opcode_byte]`.
- Opcodes include: `MOVI` (`0x3a`), `MOV` (`0x11`), `ADD` (`0x7c`), `SUB` (`0x7d`), `ADDI` (`0x80`), `MUL` (`0x6b`), `XOR` (`0x52`), `AND` (`0x53`), `OR` (`0x54`), `SHL` (`0x2b`), `SHR` (`0x2c`), `ROR` (`0x29`/`0x2a`), `CMP` (`0x90`), `JMP`/`JZ`/`JNZ` (`0xa0`/`0xa1`/`0xa2`), `LOADB` (`0xc4`), `STOREB` (`0xc5`), `READ_ROM` (`0xc6`), `IN_BYTE` (`0xe0`), `OUT_BYTE` (`0xe1`).

Decision:
- logic_type: vm
- status: in_progress
- tools: Ghidra, Python, Z3

Next action:
- Disassemble the embedded ROM bytecode at `0x100e80` to reconstruct the VM program and validation logic.

### 2026-07-26 — 8-Layer SPN Inversion (Approach 03)

Evidence:
- Extracted 32x32 GF(2) linear mixing matrix M from VM disassembly PC 0x0070 to 0x1070 and inverted M using Gaussian elimination over GF(2).
- Reversed 8 rounds of SPN: `state XOR Kk -> inv_M -> inv_SBOX` for k = 8 down to 1, followed by XOR K0.
- Forward-verified recovered input against ROM target 0x12e4: state matched target byte-for-byte (PASS).
- Computed 26-byte flag via XOR with ROM 0x1304: `HTB{c1nd3r_3ng1n3_unw0und}`.
- Written solver to `artifacts/solve_cinder_correct_spn.py` and flag to `flag.txt`.

