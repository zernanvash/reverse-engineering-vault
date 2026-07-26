---
target: secondhand
sha256: 759a3f1d80d113d08b473b54a73555a3fbd27cfd53b8478198a8665d53e5ebbb
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x4011a0
stripped: false
protections:
  pie: false
  nx: true
  canary: false
  relro: full
entropy_status: normal
logic_type: mixed
confidence: medium
status: solved
flag: "HTB{WHY_S00_345Y_H0N}"
---

### 2026-07-26 — Analysis Update

Evidence:
- Source: b_roll function at 0x401370
- Key facts: 28-byte checksum using ROL3+XOR rolling algorithm against expected bytes at 0x402040

Decision:
- entropy_status: normal
- logic_type: math (checksum-based validation)
- tools: Python, capstone
- confidence: high

Next action:
- Correct the solved status — b_roll input `HTB{secondhand_rough_cut_v3}` is a narrative decoy, not the flag.

---

### 2026-07-26 — Correction: b_roll is decoy, threat_level_midnight is the real validator

Evidence:
- Source: user confirmation, disassembly of threat_level_midnight at 0x4014f0
- Key facts: 16-byte custom SPN with S(x)=(x*27)%256^0x63, PRNG seed=0x9e3779b97f4a7c15, 10 rounds, rotor pass. Final state must equal 0x7ac4119e386df0528b2fd74019a663ec.

Decision:
- b_roll `HTB{secondhand_rough_cut_v3}` is NOT the flag (confirmed wrong)
- The correct flag is the 16-byte input that passes threat_level_midnight
- logic_type: mixed
- confidence: medium

Next action:
- Implement forward model of threat_level_midnight, invert to find 16-byte input

---

### 2026-07-26 — SOLVED: JIT special case bypass

Evidence:
- Source: Disassembly of hash dispatcher at 0x401d90 and hash function at 0x401dd0
- Key facts: For len=8, the dispatcher jumps to offset 6 within the hash function, hitting a special case check. If JIT result == `0xb8491337c0debabe`, hash returns immediately (rax unchanged = JIT result), bypassing the rolling hash. SplitMix64 seeded with the input bytes generates the flag.

Decision:
- The JIT path is NOT a decoy — it's the real validator with a built-in special case bypass
- The earlier JIT analysis used an incorrect seed computation
- Correct input: `0f6880178d2f3828` (8 bytes, LE) = `0x28382f8d1780680f` (uint64)

Next action:
- (none — challenge solved)

Flag: `HTB{WHY_S00_345Y_H0N}`

---

### 2026-07-26 — Analysis Update

Evidence:
- Source: JIT analysis, SplitMix64 verification, patched binary run
- Key facts: JIT path produces non-printable output; narrative hints ("honest take got cut", "start from the inner crease") point to middle path (b_roll)

Decision:
- JIT 8-byte path is a decoy
- Real validation is b_roll 28-byte checksum

Next action:
- Invert b_roll checksum to recover the 28-byte input = flag
