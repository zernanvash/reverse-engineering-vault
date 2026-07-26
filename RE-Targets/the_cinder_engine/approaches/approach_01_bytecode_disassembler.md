# Approach 01 — Bytecode Disassembler & Control Flow Recovery

**Slug**: bytecode_disassembler
**Status**: PENDING
**Confidence**: HIGH
**Estimated Time**: 10 min
**Tier**: 2
**Tools**: Python, ELF parsing, Ghidra decompilation reference

---

## Evidence Basis

- `FUN_00100880` in `cinder` contains a 4-byte instruction loop fetching from `DAT_00100e80`.
- Instruction fields: `uVar17` (byte 0), `uVar14` (byte 1), `uVar16` (byte 2), `bVar11` (byte 3, opcode).
- Opcodes are completely decoded in decompiled C source:
  - `0x3a`: `REG[rD] = imm16`
  - `0x11`: `REG[rD] = REG[rA]`
  - `0x7c`: `REG[rD] = REG[rA] + REG[rB]`
  - `0x7d`: `REG[rD] = REG[rA] - REG[rB]`
  - `0x80`: `REG[rD] = REG[rA] + imm16`
  - `0x6b`: `REG[rD] = REG[rA] * REG[rB]`
  - `0x52`: `REG[rD] = REG[rA] ^ REG[rB]`
  - `0x53`: `REG[rD] = REG[rA] & REG[rB]`
  - `0x54`: `REG[rD] = REG[rA] | REG[rB]`
  - `0x2b`: `REG[rD] = REG[rA] << imm5`
  - `0x2c`: `REG[rD] = REG[rA] >> imm5`
  - `0x29`/`0x2a`: `ROR` / `ROL`
  - `0x90`: `FLAG = (REG[rA] == REG[rB])`
  - `0xa0`/`0xa1`/`0xa2`: `JMP` / `JNZ` / `JZ`
  - `0xc4`: `REG[rD] = MEM[imm16 + REG[rA]]`
  - `0xc5`: `MEM[imm16 + REG[rA]] = REG[rD]`
  - `0xc6`: `REG[rD] = ROM[imm16 + REG[rA]]`
  - `0xe0`: `REG[rD] = IN_BYTE()`
  - `0xe1`: `OUT_BYTE(REG[rA])`

---

## Strategy

Write a Python disassembler `disasm_cinder.py` to dump all VM instructions from offset `0x100e80`. Reconstruct the execution flow, identify flag constraints, and map out the validation function.

---

## Steps

1. Extract ROM bytecode from ELF section `.rodata` at `0x100e80`.
2. Parse 4-byte instruction tuples `(b0, b1, b2, opcode)`.
3. Format as clean human-readable assembly lines with PC offsets.
4. Save disassembly output to `artifacts/disassembly.asm`.
5. Identify flag input reading and constraint checking.

---

## Expected Output

Readable VM assembly file showing input byte processing and comparisons.

---

## Abort Criteria

- Bytecode offset `0x100e80` is corrupt or invalid.
- Disassembler encounters unknown opcodes repeatedly.
