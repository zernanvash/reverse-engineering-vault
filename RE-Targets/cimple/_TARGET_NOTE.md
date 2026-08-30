---
target: cimple
sha256: 77adcef5e3bea9066380b401b2258b102fe78231100a9da1f32ad10130bb9747
format: PE64
arch: x86-64
bits: 64
endian: little
entry: 0x140000000
stripped: false
protections:
  pie: true
  nx: true
  canary: false
  relro: none
entropy_status: normal
logic_type: vm
confidence: high
status: solved
flag: "kaspersky{1s_c1mpl3_s1mple_3n0ugh_1ab7d0159a87f}"
---

# Target — cimple

## Analysis Log

### 2026-08-29 — Initial Triage & Architecture Analysis

Evidence:
- Source: `file`, `sha256sum`, `pefile`, extracted native extensions & bytecode disassembly.
- Binary is `CimpleManaged_ac9bc4e10212783b.exe`, a 64-bit Windows PE console executable embedding .NET managed launcher and custom native VM execution engine (`CimpleExtension.dll` / `CimpleNative_decompressed_sec1.bin`).
- The program implements a custom 24-bit block virtual machine validating a 48-character flag split into 16 3-byte blocks.
- Block execution involves custom memory manipulation handlers (`func_1n`, `func_i5`, `func_th3_`, `func_fl4g`, `func_d4rk`, `func_h1dden`) combined with bitwise bit rotations (`rol`/`ror`), masking, and state updates.
- Exported native functions extracted to `artifacts/CimpleNative_decompressed_sec1.bin`.
- Direct C execution harness `artifacts/flag_solver.c` constructed to simulate native VM iteration and recover flag blocks via brute-force state search.

Decision:
- entropy_status: normal
- logic_type: vm
- tools: pefile, dnfile, gcc, custom C harness
- block: run native C harness `flag_solver` to recover all 16 3-byte flag blocks
- confidence: high

Next action:
- Execute Approach 01: run `artifacts/flag_solver` harness to brute-force all 16 blocks and verify full flag.

### 2026-08-30 — Full Bytecode Trace & Solve

Evidence:
- Traced complete bytecode from address 0x0 to 0x76a using custom Python/Unicorn emulator.
- Identified true export function dispatch order: `('______1n', '______i5', '_____th3', '____d4rk', '____fl4g', '____th3_', '__h1dden')`.
- Reconstructed exact initial VM memory state `vm_init_memory.bin` with `mem[1536] = 0x019d7b31`, `mem[1552] = 0x9cbc386c`, `mem[1568] = 0xa73d50a8`.
- Created C solver `artifacts/fast_solver.c` which brute-forced all 16 3-byte blocks.

Decision:
- status: solved
- flag: `kaspersky{1s_c1mpl3_s1mple_3n0ugh_1ab7d0159a87f}`
