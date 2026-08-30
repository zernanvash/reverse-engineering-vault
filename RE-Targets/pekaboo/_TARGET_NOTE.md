---
target: pekaboo
sha256: 26cf06d1e43748abeaa4ac857bcb4a7a78981f76346070c462ad734612f0c793
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: "0x00103290"
stripped: true
protections:
  pie: true
  nx: true
  canary: false
  relro: partial
entropy_status: normal
logic_type: vm
confidence: high
status: solved
flag: "Thryve{Th3_Bl00d_1s_bl2ck}"
---

# pekaboo Target Notes

## Analysis Log

### 2026-08-14 — Initial Triage & GhidraMCP Analysis

Evidence:
- Source: GhidraMCP decompilation of `main` (0x00102310), `FUN_00103bf0`, `FUN_001045a0`.
- Key facts:
  - Binary reads 13 rounds of 13-character inputs from stdin.
  - Round validator `FUN_00103bf0` executes custom bytecode VM instructions per round.
  - Anti-debug checks present in rounds 0-3 (`/proc/self/status` TracerPid), rounds 4-8 (`sys_openat` `/proc/self/status`), rounds 9-12 (`/proc/<ppid>/comm` for gdb/lldb/strace/etc and LD_PRELOAD env vars).
  - Passing all 13 rounds calls `FUN_001045a0` to decrypt and print 0x1fa bytes (flag).

Decision:
- entropy_status: normal
- logic_type: vm
- tools: GhidraMCP, Python 3, Z3
- confidence: high

Next action:
- Implement Python / Z3 solver in `artifacts/solver_01_emulate_vm_z3.py` to reverse the VM constraints for each round and extract the flag.

### 2026-08-14 — Solution Verification & Solve

Evidence:
- Source: Python VM symbolic execution & GF(2) linear solver in `artifacts/solver_01_emulate_vm_z3.py`.
- Key facts:
  - Initial state initialized via `_INIT_0`, `_INIT_1`, and `_INIT_2`.
  - For each round, 104 linear equations over GF(2) are constructed from VM opcodes (0x07, 0x19, 0x6e, 0x33).
  - Solving each system yields the exact 13-character string `give me blood` for all 13 rounds.
  - Passing 13 rounds of `give me blood` into `/home/kaizo/thryvectf/rev/black_blood/pekaboo/pekaboo` unlocks the final decryption stage and prints the ASCII art and flag.

Decision:
- status: solved
- flag: "Thryve{Th3_Bl00d_1s_bl2ck}"
- confidence: high


