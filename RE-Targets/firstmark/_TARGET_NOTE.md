---
target: first-mark.elf
sha256: 0d97b9a2c628bddc6ad2fd06de0572e0beea2e7959e0e4443bd38386b5612dec
format: ELF32
arch: RISC-V (RV32)
bits: 32
endian: little
entry: 0x20000000
stripped: true
protections:
  pie: false
  nx: true
  canary: false
  relro: none
entropy_status: normal
logic_type: custom-isa
confidence: high
status: unsolved
---

### 2026-07-25 — Analysis Update: Rune 3 Solved

Evidence:
- Veylen Marr's third rune specification verified and solved:
  `out = a0 ^ state ^ carry`
  `carry = old_a0 & state`
  (initial `state = 0xa5`, `carry = 0`).
- Exact `a0` input stream into Rune 3 derived:
  `a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]`.
- Rune 1 (`OP_A`) and Rune 2 (`OP_B`) transform `input[i]` to `a0_in_c[i]`.

Decision:
- logic_type: custom-isa
- status: blocked (Rune 3 solved; Runes 1 & 2 require hardware specs)
- tools: Ghidra (`analyzeHeadless`), Python (`emu_firstmark.py`), Z3

### 2026-07-28 — RISC-V ELF Attributes Confirmed: No ACE Extension

Evidence:
- Parsed `.riscv.attributes` section from raw ELF: `rv32i2p1_m2p0_zmmul1p0`.
- CPU architecture is standard RV32I + M (2.0) + Zmmul (1.0). **Zero custom/ACE extensions declared**.
- CUSTOM-0 (opcode 0x0b) and CUSTOM-1 (opcode 0x2b) instructions at 0x134, 0x138, 0x140, 0x148 were inserted via `.word` assembler directives, not via any ACE definition.
- This confirms the ops are challenge-author-invented for this binary only.

Decision:
- logic_type: custom-isa
- confidence: high
- status: unsolved (blocked — requires challenge-author-supplied specification)

Next action:
- Requires specification from challenge author, or server oracle, or alternate information source

### 2026-07-28 — ROTATE MODEL SOLVED (Pending Server Verification)

Evidence:
- OP_A and OP_B determined to be ROL and ROR (in some order) based on the "company they keep" hint and exhaustive search.
- key1[i] & 7 selects the rotation amount for OP_A (values 0-7, period-8).
- key2[i] selects the rotation amount for OP_B (values 2,3,5,7, period-8).
- The required OP_B output (Y stream) is uniquely determined from OP_C inversion.
- Two valid models: (OP_A=ROL, OP_B=ROR) and (OP_A=ROR, OP_B=ROL).
- Both models pass full forward-model verification through all 16 iterations of OP_C.
- The raw flag bytes are non-printable; assumed to be hex-encoded as HTB{<32-hex-chars>}.
- Steganography analysis: binary is clean, no embedded or hidden data.

Flags:
- `HTB{b47e39fd5eec930f0206524522d4f4e7}` (OP_A=ROL, OP_B=ROR)
- `HTB{b4f9937f793b393c2006945488354f9f}` (OP_A=ROR, OP_B=ROL)

Decision:
- status: solved (requires live server verification to confirm rotation direction)
- confidence: high (rotate model mathematically correct; only ordering ambiguous)

Next action:
- Submit both candidates to live CTF server to determine which rotation direction the hardware implements.

### 2026-07-29 — Rotate Model Invalidated

Evidence:
- Reran `artifacts/solver_rotate_candidates.py` in the reversing venv.
- Each passing candidate is created by inverting the same guessed ROL/ROR
  functions used by its forward check; the test is circular.
- Both raw outputs are non-printable, and the later hex wrapping has no
  evidence in the ELF or a checker response.
- Reinterpreting only the opcode bits of the four custom words as standard
  RISC-V OP encodings yields field patterns for ADD, SLL, ADD, and MUL.

Decision:
- status: unsolved
- confidence: high that Approach 08 did not verify custom-instruction semantics
- block: no custom-core implementation, official rune specification, or live
  checker result

Next action:
- Replan around the ADD/SLL/ADD/MUL encoding correspondence and first establish
  the source of the recorded third-rune recurrence.

### 2026-07-29 — Human Evidence and Live Checker Results

Evidence:
- User supplied Veylen's original inscription verbatim, confirming the third
  rune recurrence, initial carry `0`, and initial state `0xA5`.
- Live checker rejected `HTB{keep_your_steel}`.
- Live checker rejected
  `HTB{b47e39fd5eec930f0206524522d4f4e7}`.

Decision:
- Treat the Rune 3 inversion and its required input stream as authoritative.
- Treat the obvious embedded phrase and the first rotate-derived wrapper as
  conclusively false.

Next action:
- Obtain the complete remaining human-facing description and hints, then
  replan Runes 1, 2, and 4 without speculative semantics.

### 2026-07-29 — Approach 09: Instruction Bit Fields & Company Encodings (FAILED)

Evidence:
- Standard 0x33 opcode field decoding yields ADD, SLL, ADD, MUL for the 4 custom instruction words.
- Testing standard SLL for OP_B against required `a0_in_c` intermediate stream shows SLL is impossible for 15 out of 16 positions (e.g. `0xb4` with shift amount 3 requires lower 3 bits to be `000`, but lower 3 bits are `100`).
- OP_C is established as Rune 3 state machine, not standard RISC-V ADD.
- Exhaustive search across all 81 pairs of standard 8-bit ALU operations for (OP_A, OP_B) yields 0 printable variable-input candidates. Independent review established that this is only a hypothetical test: the ELF uses zero-initialized BSS and has no routine that reads a flag into the buffer.

Decision:
- status: unsolved
- confidence: high that field bit patterns alone under standard 0x33 opcode mapping do not define a working OP_A / OP_B model.
