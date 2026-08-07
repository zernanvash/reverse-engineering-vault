# Approach 09 — Instruction Bit Fields & Company Encodings — FAILED

**Slug**: company_fields
**Status**: FAILED
**Confidence**: LOW
**Estimated Time**: 30 min
**Tier**: 2 (static analysis)
**Tools**: Python, capstone, pyelftools

---

## 1. Evidence Basis & Audit Objectives

1. **Instruction Word Field Mapping**:
   - `0x00b5050b` (OP_A): opcode `0x0b` (CUSTOM-0), `funct3=0`, `funct7=0`, `rd=a0`, `rs1=a0`, `rs2=a1` (where `a1 = KEY1[i] & 7`).
   - `0x00b5150b` (OP_B): opcode `0x0b` (CUSTOM-0), `funct3=1`, `funct7=0`, `rd=a0`, `rs1=a0`, `rs2=a1` (where `a1 = KEY2[i]`).
   - `0x00c5052b` (OP_C): opcode `0x2b` (CUSTOM-1), `funct3=0`, `funct7=0`, `rd=a0`, `rs1=a0`, `rs2=a2` (where `a2 = chain/state`, initial `0xA5`).
   - `0x02d5002b` (OP_D): opcode `0x2b` (CUSTOM-1), `funct3=0`, `funct7=1`, `rd=zero`, `rs1=a0`, `rs2=a3` (where `a3 = KEY3[i]`).

2. **Standard 0x33 Opcode Substitution**:
   Replacing `0x0b`/`0x2b` with standard RISC-V `0x33` OP opcode yields:
   - `0x00b50533` -> `ADD a0, a0, a1`
   - `0x00b51533` -> `SLL a0, a0, a1`
   - `0x00c50533` -> `ADD a0, a0, a2`
   - `0x02d50033` -> `MUL zero, a0, a3`

3. **Loop Topology Verification directly from ELF**:
   - Loop starts at `0x20000110`, counter `s1` (`0` to `15`), bound `0x10` checked at `0x20000150` via `blt s1, t0, -0x40`.
   - Iteration steps:
     - `0x20000114`: load `input[i]` into `a0`
     - `0x2000011c`: load `KEY1[i]` into `a1`, `andi a1, a1, 7` at `0x20000120`
     - `0x20000124`: `OP_A` (`a0`, `a1`)
     - `0x2000012c`: load `KEY2[i]` into `a1`
     - `0x20000130`: `OP_B` (`a0`, `a1`)
     - `0x20000134`: `OP_C` (`a0`, `a2`) (where `a2` is initialized to `0xA5` before loop at `0x200000f4`)
     - `0x20000138`: `mv a2, a0` (chain update with output of `OP_C`)
     - `0x20000140`: load `KEY3[i]` into `a3`
     - `0x20000144`: `OP_D` (`a0`, `a3`)

4. **Authoritative Rune 3 (`OP_C`) State Machine**:
   - Veylen's third rune recurrence: `out = a0 ^ state ^ carry`, `next_carry = old_a0 & state`, `next_state = out`.
   - Initial state = `0xA5`, initial carry = `0`.
   - Unique required Rune 3 input stream derived from `KEY3`:
     `a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]`.

---

## 2. Testing & Findings

### Test 1: Standard SLL Incompatibility
- `OP_B` decoded under standard `0x33` mapping is `SLL a0, a0, a1`.
- SLL by `k2` shift bits requires the resulting byte to have at least `k2` trailing zero bits (`000...`).
- At iteration 0: `KEY2[0] = 3`, required output `a0_in_c[0] = 0xb4` (`0b10110100`). Lower 3 bits are `100` (not `000`).
- Out of 16 iterations, standard `SLL` is mathematically impossible for 15 positions.

### Test 2: Full ALU Op Pair Search
- Evaluated all 81 pairs of 8-bit operations `{ADD, SUB, RSUB, XOR, SLL, SRL, ROL, ROR, MUL}` for `(OP_A, OP_B)` mapping `flag[i]` to `a0_in_c[i]`.
- Result: **0** operation pairs produce printable ASCII bytes for all 16 flag positions.
- Independent review caveat: the ELF does not read a submitted flag into this
  buffer; `input[i]` comes from zero-initialized BSS. The printable-input
  search is therefore hypothetical, not a faithful execution model.

---

## 3. Conclusion & Failure Rationale

Instruction bit field decodings under standard RISC-V opcode `0x33` provide opcode field structure (ADD, SLL, ADD, MUL), but custom opcodes `0x0b` (CUSTOM-0) and `0x2b` (CUSTOM-1) represent author-invented custom logic. Standard `SLL` is mathematically incompatible with the required intermediate stream `a0_in_c` at 15 of 16 indices, and `OP_C` implements Veylen's Rune 3 state machine rather than standard addition. The printable-variable-input search is not part of the actual zero-BSS topology. Field encodings alone do not establish a working model without external hardware specification or execution trace.

---

## 4. Forbidden Candidates & Anti-Patterns

- `HTB{keep_your_steel}` — REJECTED by live checker.
- `HTB{b47e39fd5eec930f0206524522d4f4e7}` — REJECTED by live checker.
- Do not make circular forward-model checks using guessed inverses.
- Do not propose unverified hex wrappers.
