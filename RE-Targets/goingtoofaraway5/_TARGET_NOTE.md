---
target: goingtoofaraway5.exe
sha256: 4250d40739aab526e7b7745820cfc90509135cdb09c868491b0fe53c359d5ac6
format: PE32
arch: x86
bits: 32
endian: little
entry: 0x00401000
stripped: false
protections:
  pie: false
  nx: false
  canary: false
  relro: none
entropy_status: normal
logic_type: obfuscated
confidence: high
status: solved
flag: This_is_totally_flag
---

### 2026-07-22 — Solved

Evidence:
- PE32 GUI executable, 4608 bytes, 3 sections (.text, .rdata, .data)
- Imports: only GetStdHandle, WriteFile, ExitProcess (output-only binary)
- 101 newline-separated fake flag strings in .data, all decoys
- Heavily obfuscated code with 15 NOP padding bytes and junk instructions forming infinite loops
- Unpatched binary loops infinitely; patched binary outputs decoy strings and exits
- 5 specific string addresses pushed in success path (0x4034f2, 0x403184, 0x4034a3, 0x403013, 0x40304c)
- 5th pushed string (1-indexed) = "This_is_totally_flag" at address 0x40304c

Decision:
- Challenge name "goingtoofaraway5" = go past all decoys ("too far away") to find #5
- String "This_is_totally_flag" uniquely claims to be the real flag among 101 decoys
- logic_type: obfuscated decoy challenge
- status: solved
- flag: "This_is_totally_flag"
