---
target: the_emptiness_machine
sha256: d611b97693795976b70c7968f42f485256f1aaf8179469b14d9d143cfd8710bf
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x10c0
stripped: false
protections:
  pie: true
  nx: true
  canary: false
  relro: full
entropy_status: normal
logic_type: mixed
confidence: high
status: solved
flag: "HTB{f4ll1ng_4_th3_pr0m1s3_0f_th3_3mptin355_m4ch1ne :)_ec48bb29f4d0691deabcdcc259f8743b}"
---

# Target: The Emptiness Machine

## Phase 1: Triage Signatures

- Binary:
  `/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine`
- Remote: `154.57.164.67:30121`
- Binary SHA256:
  `d611b97693795976b70c7968f42f485256f1aaf8179469b14d9d143cfd8710bf`
- Format: ELF64 PIE, amd64, little-endian, dynamically linked, not stripped
- Interpreter: `./glibc/ld-linux-x86-64.so.2`
- Bundled libc: Ubuntu glibc 2.39 (`2.39-0ubuntu8.7`)
- Libc SHA256:
  `d8db8739a1633c972cec6a4fe0566bdcec6fd088f98723492ab0361f66238f75`
- Protections: PIE, Full RELRO, NX, no stack canary, IBT and SHSTK ELF
  properties
- Imports: `puts`, `setbuf`, `printf`, `__isoc99_scanf`
- Packing: no evidence; `.text` entropy 5.032 and `.rodata` entropy 3.899

## Phase 2: Matrix Evaluation Status

- [x] Checked file format and architecture
- [x] Checked section entropy
- [x] Classified packing status
- [x] Classified core logic type
- [x] Identified input vector
- [x] Identified current bottleneck

## Evidence Model

The only challenge logic is `main` at PIE-relative address `0x11a9`.

After disabling buffering on stdin and stdout, it performs two attacker-
controlled writes into libc stream objects:

```c
puts(banner);
printf(first_prompt);
scanf("%40s", stdout);
printf(second_prompt);
scanf("%224s", stderr);
return;
```

Observed format strings:

- `0x273d`: `%40s`
- `0x2825`: `%224s`

The first write starts at `_IO_2_1_stdout_` and can replace its first 40 bytes
before the second `printf`. The second write starts at `_IO_2_1_stderr_` and
covers exactly 224 bytes (`0xe0`), the exported size of the supplied libc's
`_IO_2_1_stderr_` object. It therefore reaches the `_IO_FILE_plus` vtable
pointer.

Relevant supplied-libc symbols:

```text
system             0x058750
setcontext         0x04a960
_IO_wfile_overflow 0x08ce20
execve             0x0eef30
_IO_file_jumps     0x202030
_IO_wfile_jumps    0x202228
_IO_2_1_stderr_    0x2044e0
_IO_2_1_stdout_    0x2045c0
```

## Analysis Log

### 2026-07-29 — Initial Static Triage

Evidence:
- Source: `file`, `sha256sum`, `strings`, pwntools `ELF.checksec()`,
  `readelf`, `objdump`, pyelftools section entropy, and supplied-libc symbols.
- `main` has no local stack allocation and no ordinary stack buffer.
- The two `%s` conversions intentionally use the libc `stdout` and `stderr`
  objects as destinations.
- `%40s` corrupts the head of stdout before a subsequent `printf`.
- `%224s` covers the complete 224-byte stderr object, including its vtable.
- Full RELRO removes a GOT-overwrite path.
- Glibc 2.39 has vtable validation and no malloc/free-hook route; an FSOP
  construction must use a permitted libc jump table or another validated
  control-transfer path.

Decision:
- entropy_status: normal
- logic_type: mixed (libc FILE-state corruption / FSOP)
- tools: GhidraMCP, objdump, readelf, pwntools, pyelftools
- block: exact stdout leak state and glibc 2.39 wide-FILE trigger fields require
  local BUILD verification
- confidence: high

GhidraMCP confirmation:
- Ghidra reported program `the_emptiness_machine` with the exact supplied
  executable path, language `x86:LE:64:default`, and image base `0x100000`.
- Ghidra decompiled `main` at `0x1011a9` and independently confirmed
  `scanf(format, stdout)`, then `printf`, then `scanf("%224s", stderr)`.
- XREFs at `0x101206/0x10120d` point to the first format and XREFs at
  `0x101238/0x10123f` point to `%224s`.
- Ghidra's imports and strings match the CLI evidence.

Next action:
- Execute Approach 01: construct and locally verify the stdout libc leak, then
  build a glibc 2.39-valid stderr FSOP payload using the supplied library.

### 2026-07-29 — Verified Solve

Evidence:
- Source: final saved pwntools solver, supplied-libc disassembly, local shell
  verification, and two independent remote connections.
- A 33-byte stdout payload sets `_flags=0xfbad1800`, clears the read pointers,
  and partially lowers `_IO_write_base`. The following `printf` discloses
  `_IO_wfile_jumps`.
- The solver locates the leaked jump-table pointer without relying on a fixed
  banner length and subtracts the supplied offset `0x202228`.
- The 224-byte stderr payload uses `stderr-0x10` as `_IO_wide_data`.
  Wide write base/ptr become `0/1`, satisfying `_IO_flush_all`; wide buf base
  remains NULL, reaching `_IO_wdoallocbuf`.
- `_IO_wfile_jumps` is the primary validated vtable. The fake wide vtable is at
  `stderr+0x18`, making its `+0x68` `__doallocate` slot alias
  `stderr+0x80`, where the solver stores `system`.
- `system(stderr)` receives `dash`. The leading byte `0x64` keeps the required
  FILE flag bits clear.
- The solver rejects ASLR layouts whose embedded pointers contain scanf
  whitespace and reconnects.
- Local output contained `EMPTINESS_MACHINE_PWNED`.
- Both remote runs returned the exact same flag.

Decision:
- entropy_status: normal
- logic_type: mixed
- tools: GhidraMCP, objdump, readelf, GDB, pwntools, supplied glibc
- block: none
- confidence: high

Next action:
- None. Target solved and independently verified.
