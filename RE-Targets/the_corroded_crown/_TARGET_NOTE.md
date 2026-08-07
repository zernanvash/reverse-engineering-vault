---
target: corroded_crown
sha256: c6d54a6d84c057cc65c2fa76491ba1300ee7dfc1156a66408b411c30785fd2b8
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x1938
stripped: false
protections:
  pie: true
  nx: false
  canary: true
  relro: full
entropy_status: normal
logic_type: mixed
confidence: high
status: solved
flag: "HTB{th3_cr0wn_h45_b33n_p01s0n3d_638e7f7fe275d3a76a55d2c461ea5099}"
---

# Target: The Corroded Crown

## Phase 1: Triage Signatures

- File name: `/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/challenge/corroded_crown`
- Remote service: `154.57.164.71:31921`
- SHA256: `c6d54a6d84c057cc65c2fa76491ba1300ee7dfc1156a66408b411c30785fd2b8`
- Format: ELF64 PIE, amd64, little-endian, dynamically linked, not stripped
- Interpreter: `./glibc/ld-linux-x86-64.so.2`
- Bundled libc: Ubuntu glibc 2.31 (`2.31-0ubuntu9.17`)
- Libc SHA256: `45da41d458c90f934a4d79bc9147871c50f36f2ffac28b0d15ee6aec869faba0`
- Protections: Full RELRO, stack canary, PIE, executable GNU stack
- Imports: `malloc`, `free`, `read`, `write`, `printf`, `puts`, `atoi`, `setvbuf`, `memset`
- Symbols of interest: `relic`, `forge_relic`, `inscribe_relic`, `inspect_relic`, `destroy_relic`, `check_slot`, `main`
- Sections: conventional ELF layout; `.text` entropy 5.388 and `.rodata` entropy 4.425
- Packing: no packer evidence; normal section permissions and imports

## Phase 2: Matrix Evaluation Status

- [x] Checked file format and architecture
- [x] Checked section entropy
- [x] Classified packing status
- [x] Classified core logic type
- [x] Identified input vector
- [x] Identified current bottleneck

## Evidence Model

The global `relic` array occupies 1024 bytes at relative address `0x4040`. Every
entry is 16 bytes:

```c
struct relic_slot {
    void *data;       // +0x0
    int size;         // +0x8
    unsigned char active; // +0xc
};
```

Observed operation topology:

- `forge_relic` (`0x121c`): accepts indices 0..63 and any non-negative signed
  integer size, calls `malloc(size)`, stores pointer/size, and sets `active = 1`.
- `inscribe_relic` (`0x139d`): validates only the index, then executes
  `read(0, slot->data, slot->size)`. It does not check `active`.
- `inspect_relic` (`0x14ba`): validates only the index, then executes
  `write(1, slot->data, slot->size)`. It does not check `active`.
- `destroy_relic` (`0x15b0`): if `active == 1`, calls `free(slot->data)` and
  sets only `active = 0`. The pointer and size remain intact.

This establishes a use-after-free read/write primitive. With the supplied glibc
2.31, a freed large chunk can disclose an unsorted-bin arena pointer and a freed
tcache chunk's forward pointer can be overwritten without safe-linking.

## Analysis Log

### 2026-07-29 — Initial Static Triage

Evidence:
- Source: `file`, `sha256sum`, `strings`, pwntools `ELF.checksec()`,
  `readelf`, `objdump`, and section-entropy calculation using pyelftools.
- The target is an unstripped amd64 PIE using the supplied Ubuntu glibc 2.31.
- The service exposes 64 heap-object slots with allocate, edit, show, and free
  operations.
- `destroy_relic` preserves the freed pointer and allocation size.
- `inscribe_relic` and `inspect_relic` operate through stale entries without
  checking the active flag.
- No section has suspicious entropy or an unusual packed layout.

Decision:
- entropy_status: normal
- logic_type: mixed (heap allocator state machine plus memory corruption)
- tools: file, strings, readelf, objdump, pwntools, pyelftools
- block: exact runtime arena-leak delta and menu synchronization remain to be
  confirmed during BUILD
- confidence: high

GhidraMCP confirmation:
- Ghidra reported program `corroded_crown`, executable path matching the target,
  language `x86:LE:64:default`, image base `0x100000`, 53 functions, and 133
  symbols.
- Decompiled `forge_relic` at `0x10121c`, `inscribe_relic` at `0x10139d`,
  `inspect_relic` at `0x1014ba`, `destroy_relic` at `0x1015b0`, and `main` at
  `0x10180b`.
- The decompiler independently confirms the 16-byte slot topology and that
  Inscribe/Inspect omit an active-state check.
- XREFs to `relic` fields at `0x104040`, `0x104048`, and `0x10404c` match the
  pointer, size, and active-field accesses identified by CLI disassembly.
- Ghidra's import and string listings match the CLI triage evidence.

Next action:
- Execute Approach 01: confirm the unsorted-bin leak delta locally, then use the
  UAF write to poison a tcache bin toward `__free_hook` and trigger
  `system("/bin/sh")`.

### 2026-07-29 — Verified Solve

Evidence:
- Source: saved pwntools solver, repeated local executions against the bundled
  loader/libc, and two independent connections to `154.57.164.71:31921`.
- A guarded freed `0x500` chunk disclosed an unsorted-bin pointer at the exact
  bundled-libc delta `0x1ecbe0`.
- The supplied glibc accepted an unencoded tcache forward pointer, confirming
  the expected pre-safe-linking behavior.
- `__free_hook` has libc offset `0x1eee48`; poisoning
  `__free_hook - 8` satisfied 16-byte tcache alignment.
- Writing eight padding bytes followed by `system`, then freeing an active
  `/bin/sh\x00` chunk, produced a shell.
- Local verification returned `CORRODED_CROWN_PWNED`.
- Both remote reruns returned
  `HTB{th3_cr0wn_h45_b33n_p01s0n3d_638e7f7fe275d3a76a55d2c461ea5099}`.

Decision:
- entropy_status: normal
- logic_type: mixed
- tools: GhidraMCP, objdump, readelf, pwntools, bundled glibc
- block: none
- confidence: high

Next action:
- None. Target solved and independently verified.
