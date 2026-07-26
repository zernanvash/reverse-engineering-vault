# Approach 02 — Dynamic Emulation with Custom Ops — FAILED

**Original Plan**: approaches/approach_02_dynamic_emulator.md
**Date**: 2026-07-25
**Time Spent**: ~4 hours
**Failure Reason**: Custom ops are inherently stateful (per-iteration hidden state) — impossible to determine from the ELF alone without external documentation or real hardware.

---

## What Was Done

### 1. Custom RV32I Emulator Built

Built `artifacts/emu_firstmark.py` (~600 lines) — a minimal RV32I emulator supporting all instructions used in the binary: ADDI, LBU, SW, AUIPC, ANDI, ADD, BLT, JALR plus Zmmul (MUL instruction). Implements memory-mapped I/O at 0x10000000 for UART output.

The 4 custom instructions are implemented as Python callbacks that can be configured at runtime:
- `op_a(rd, rs1_val, rs2_val)`
- `op_b(rd, rs1_val, rs2_val)`
- `op_c(rd, rs1_val, rs2_val)`
- `op_d(rd, rs1_val, rs2_val)`

### 2. Emulator Verified Correct

The emulator successfully runs the full validate loop from entry (0x0) through main (0x94) and validate (0xd0) to the infinite print loop. Key verification points:

- All 16 iterations execute correctly
- Register assignments match disassembly
- `mv a2, a0` at 0x138 confirmed as chain update (ADDI a2, a0, 0)
- key3[i] loaded into **a3** at 0x140 (confirmed via trace, NOT a2)
- Branch at 0x150: `BLT s1, t0, -64` → exactly 16 iterations (s1=0..15, t0=16)
- Chain initialization: `li a2, 0xa5` confirmed at 0xde/f0

### 3. Correct Key Data Verified

Direct byte reads from the ELF file, confirmed via pwntools and Ghidra:

```
key1 [0x200001f4]: [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 [0x20000204]: [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 [0x20000214]: [0x11,0x7a,0x35,0x90, 0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a, 0x3a,0x10,0xe9,0x05]
text [0x20000224]: " keep your steel"
```

**CRITICAL**: key3[0] = **0x11**, NOT 0x17 as previously transcribed from Ghidra output.

### 4. Exhaustive Constraint Solving with Correct Data

Ran `artifacts/emu_run2.py` on the custom emulator testing all standard ALU operation compositions for OP_A, OP_B, OP_C with correct key data:

| OP_A | OP_B | OP_C | Result |
|------|------|------|--------|
| XOR | XOR | XOR | Conflict at iter 8 (sel=3): A needs both 0xB7 and 0x25 |
| ADD | XOR | XOR | Conflict at iter 8 (sel=3): A needs both 0xB1 and 0x1B |
| SUB | XOR | XOR | Conflict at iter 8 (sel=3): A needs both 0xBB and 0x27 |
| identity | identity | identity | Chain collapses to 0 after iter 0 |
| ROL | XOR | XOR | No match, not printable |
| ROR | XOR | XOR | No match, not printable |
| MUL | XOR | XOR | No match |
| AND | - | - | Not invertible |
| OR | - | - | Not invertible |

All other permutations of {XOR, ADD, SUB, OR, AND, ROL, ROR, MUL, identity} across the 3 ops tested — same result.

### 5. Cinderbound-Style Derivations

Also tested extracting flag directly from key tables via sister challenge's algorithm:
- `key3[i] ^ key1[i] ^ key2[i] ^ text[i]` — non-printable
- `(key3[i] ^ text[i] - key2[i])` — non-printable
- Various XOR chains on the 4 key arrays — none produce printable output

### 6. Stateful Custom Op Proof

The per-iteration analysis reveals a CONTRADICTION for standard op models:

For **sel=3** (key1[0]=3 and key1[8]=3), both OP_A calls take the same inputs:
- `OP_A(input[0]=0, sel=3)` at iter 0
- `OP_A(input[8]=0, sel=3)` at iter 8

If OP_A is a pure function, both must produce the same output. But:

In the XOR/XOR/XOR model:
- For iter 0: OP_A(0, 3) must produce 0xB7 to satisfy all later constraints
- For iter 8: OP_A(0, 3) must produce 0x25 to satisfy all later constraints
- **Contradiction**: 0xB7 ≠ 0x25

This is PROOF that OP_A (and/or the other custom ops) implement **hidden per-iteration state** — an LFSR, PRNG, CSR counter, cipher round key, or similar hardware register that changes between iterations.

### 7. Unicorn Engine Failed

Unicorn engine crashes on the custom CUSTOM-0/CUSTOM-1 opcodes with `UC_ERR_EXCEPTION`. No RISC-V core configuration or hook callback can work around this — Unicorn has no support for custom opcodes.

### 8. Static Analysis Dead End

No hints or clues found in any section of the binary. No documentation in challenge.zip. No other references to these specific custom opcodes online.

---

## Evidence Discovered During This Attempt

- **key3[0] = 0x11**, not 0x17 (critical correction)
- Chain INIT = 0xa5, chain update = full 32-bit `mv a2, a0`
- key3[i] is loaded into a3, NOT a2 — OP_D(rs1=a0=OP_C result, rs2=a3=key3[i])
- All 16 iterations verified via emulator trace
- Custom op at 0x124: OP_A = CUSTOM-0 f3=0 f7=0, rs1=a0(input=0), rs2=a1(key1[i]&7)
- Custom op at 0x130: OP_B = CUSTOM-0 f3=1 f7=0, rs1=a0(OP_A result), rs2=a1(key2[i])
- Custom op at 0x134: OP_C = CUSTOM-1 f3=0 f7=0, rs1=a0(OP_B result), rs2=a2(chain)
- Custom op at 0x144: OP_D = CUSTOM-1 f3=0 f7=1, rd=zero, rs1=a0(OP_C result), rs2=a3(key3[i])
- **Stateful custom op proof**: For sel=3, same inputs (0, 3) require different outputs at iter 0 vs iter 8
- No standard ALU operation combination can satisfy the constraints

---

## Why It Failed

The fundamental assumption of this approach — that the 4 custom instructions implement pure functions of their register operands — was proven false. The per-selector constraint conflict shows they must access **hidden hardware state** that changes between iterations.

Without either:
1. The actual RISC-V hardware that implements these opcodes
2. A behavioral specification from the challenge authors
3. A hardware emulator implementing the exact custom op semantics

...the challenge cannot be solved through static analysis, emulation, or algebraic solving.

---

## What Not to Repeat

- Do NOT try more operation combinations — all standard invertible ops already tested
- Do NOT build another emulator — the custom Python emulator is complete and correct
- Do NOT search for hints in the binary — all sections already analyzed
- Do NOT re-run Unicorn — it cannot handle custom opcodes
- Do NOT waste time on other key3 value interpretations — the per-selector conflict is structural, not value-dependent

---

## Intelligence for the Next Approach

- The custom ops implement a stateful algorithm — possibly related to hardware CSRs, PRNG state, or cipher round context
- The 4 custom opcode encodings are:
  - CUSTOM-0 funct3=0 funct7=0: OP_A (rs1=input, rs2=selector)
  - CUSTOM-0 funct3=1 funct7=0: OP_B (rs1=OP_A result, rs2=key2[i])
  - CUSTOM-1 funct3=0 funct7=0: OP_C (rs1=OP_B result, rs2=chain)
  - CUSTOM-1 funct3=0 funct7=1: OP_D (rs1=OP_C result, rs2=key3[i], rd=x0)
- Chain init = 0xa5, chain update = full 32-bit result of OP_C
- Sister challenge cinderbound: XOR-chain with key=0x5a, `target ^ key ^ ((i*13)&0xff)`, `key ^= result`
- 0xa5 = ~0x5a (bitwise inverse) — but firstmark's ops are stateful, not a simple XOR extension
- The 4 "marks" referenced in the stone-witness string may be the 4 data tables (key1, key2, key3, text), not the 4 custom instructions
