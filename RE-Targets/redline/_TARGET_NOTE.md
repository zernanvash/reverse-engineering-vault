---
target: redline
sha256: 9c5d8af636748bbcc4a014b5271921155ee70a4a722c55ccdba29116287b85aa
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x00401780
stripped: true
protections:
  pie: false
  nx: true
  canary: false
  relro: partial
entropy_status: normal
logic_type: math
confidence: high
status: solved
flag: "ThryveCTF{red_black_relays_dont_lie}"
---

## Target Overview

`redline` is an ELF 64-bit x86-64 statically-linked, stripped binary with No PIE (loaded at `0x400000`). It prompts the user for a 36-byte (`0x24`) credential, expands the 288 input bits into dual-rail wire state, evaluates a network of 2,972 logic gates across 896 internal wires, and compares 320 output wires against target bits in `DAT_0047ef20`.

## Analysis Log

### 2026-08-15 — Circuit Decompilation & Algebraic Solving

Evidence:
- Disassembly of `main` at `0x00401780` reads 36 bytes (`0x24`) into a buffer.
- Wire buffer initialized at `DAT_004b2b00` (896 elements of 2 bytes each).
- Gates table located at `0x4a14a0` to `0x4ace60` contains 2,972 gate structs (16 bytes each: `fn_ptr`, `in1`, `in2`, `out`, `pad`).
- Gate handlers:
  - `0x401bb0` (`NOT`): `wire[in2] = ~wire[in1]`
  - `0x401bd0` (`XOR`): `wire[out] = wire[in1] ^ wire[in2]`
  - `0x401c00` (`NAND`): `wire[out] = ~(wire[in1] & wire[in2])`
  - `0x401c30` (`SPLIT`): duplicates wire value
  - `0x401c60` (`RAND_MASK`): XOR with random bit, neutralized in downstream XOR pairs
- Output check table at `0x47ec00` (320 output wire indices) compared against 320 bits in `0x47ef20`.
- Dual-rail cancellation and Algebraic Normal Form (ANF) polynomial reduction reveals every output bit has algebraic degree $\le 2$ over the 288 input bits.
- Exact ANF structure consists of 160 purely linear equations and 160 quadratic equations containing exactly one monomial pair $(x_u \land x_v)$.
- Under printable ASCII constraints ($x_{8k+7} = 0$), 36 quadratic pairs vanish, yielding 232 linear equations with rank 231 over $\text{GF}(2)$.
- Testing standard flag prefix `ThryveCTF{` and closing brace `}` reduces the free variable space to 16 variables ($2^{16} = 65,536$ states).
- Fast parity-accelerated linear evaluation recovers the exact unique flag in 0.02 seconds.

Decision:
- entropy_status: normal
- logic_type: math
- tools: Python, GF(2) Gaussian Elimination, ANF Polynomial Reduction
- confidence: high
- status: solved
- flag: `ThryveCTF{red_black_relays_dont_lie}`
