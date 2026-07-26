---
target: ringtrue
sha256: 8014ba38b5203ab41d8b442af1f380af38ca57fcae676e8788aba743b17d9129
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x1220
stripped: false
protections:
  pie: true
  nx: true
  canary: true
  relro: full
entropy_status: normal
logic_type: mlp-inverse
confidence: high
status: solved
flag: "HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}"
---

# Target: ringtrue — SOLVED

## Summary

Cyber Apocalypse CTF 2026 RE challenge. Input 8 tones that pass through 3-layer MLP (8-8-8-8) producing ECHO_S output. SHA-256 of input bytes XOR'd with VOW_CIPHER reveals the flag.

### Solution

**Input**: `83 97 108 116 67 114 119 110` (ASCII: "SaltCrwn")
**Flag**: `HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}`
**Method**: Z3 Int solver (0.4s runtime)
