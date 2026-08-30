---
target: LvHaMaze.exe
sha256: f5ea238e54ba0c20872ded53669b07d7983aa8c64fbc21ed11937bbcc66dc82b
format: PE64
arch: x86-64
bits: 64
endian: little
entry: "0x51b69"
stripped: false
protections:
  pie: true
  nx: true
  canary: false
  relro: none
entropy_status: normal
logic_type: vm
confidence: high
status: unsolved
flag: ""
---

# Analysis Log

### 2026-08-14 — Initial Triage & VM Dispatcher Discovery

Evidence:
- Source: PE headers (`pefile`), entrypoint disassembly (`capstone`).
- Single PE section `.lvha` with RWX characteristics `0xe00000e0`.
- Entrypoint at RVA `0x51b69` saves all 64-bit general-purpose registers and enters helper routine at `0x518ce`.
- Routine at `0x518ce` is a custom bytecode Virtual Machine (VM) loop fetching opcodes from `[r8 + rdx]`:
  - `0xCC`: Load 64-bit immediate / pointer into VM virtual register stack `[rsp + reg*8 + 0x20]`.
  - `0x19`: MOV virtual reg, reg.
  - `0xF5`: ADD virtual reg, reg.
  - `0x27`: SUB virtual reg, reg.
  - `0x52`: IMUL virtual reg, reg.
  - `0xA1`: XOR virtual reg, reg.
- Comments on crackmes.one reveal flag format / solve hint: `LvHa{LvHa-bin2bin-vm}`.

Decision:
- entropy_status: normal
- logic_type: vm
- tools: capstone, pefile, python, unicorn / gdb / ghidra
- block: none
- confidence: high

Next action:
- Lift VM opcodes or trace bytecode execution / disassembly to reverse the flag validation or maze logic.
