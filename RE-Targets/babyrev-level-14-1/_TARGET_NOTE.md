---
target: babyrev-level-14-1
sha256: 7803cbcf0611ffaead6444644f3309964fc4540c087750db540b49f576960114
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x101180
stripped: true
protections:
  pie: true
  nx: true
  canary: true
  relro: full
entropy_status: normal
logic_type: state-machine
confidence: high
status: solved
flag: "pwn.college{E3mcOPid4zABXY9cnDrLdC6AoA4.QX2UzMzwCN0MzN3EzW}"
---

# Target Note — babyrev-level-14-1

## Analysis Log

### 2026-08-08 — Initial GhidraMCP Triage

Evidence:
- `file`: stripped x86-64 PIE ELF, dynamically linked, GNU/Linux.
- SHA256: `7803cbcf0611ffaead6444644f3309964fc4540c087750db540b49f576960114`.
- pwntools `ELF.checksec()`: Full RELRO, canary, NX, PIE, SHSTK, and IBT enabled.
- GhidraMCP `get_current_program_info`: executable path `/home/kaizo/challenges/pwncollege/babyrev-level-14-1`, image base `0x100000`, entry `0x101180`, GCC, 71 functions.
- GhidraMCP strings: the challenge describes a custom Yan85 emulator and exposes success/failure strings plus `/flag`.
- GhidraMCP decompilation of `FUN_00101a97`: reads four bytes into state memory at offset `0x62`; constructs bytes `dc d2 ec 89` at offset `0x82`; compares the two regions with `memcmp(..., 4)`.
- GhidraMCP decompilation of `FUN_00101533`, `FUN_00101415`, `FUN_00101687`, and `FUN_00101568`: confirms register assignment, register mapping, memory stores, and address increments used by the validator.
- GhidraMCP xref: success string at `0x102019` is referenced by `FUN_00101a97` at `0x101cbd`.

Decision:
- entropy_status: normal; standard ELF layout/imports and direct readable control flow provide no packing evidence.
- logic_type: state-machine; validation is expressed through a small emulated register/memory interface.
- tools: GhidraMCP, `file`, `sha256sum`, `strings`, pwntools checksec.
- block: PLAN tier may not execute the binary or solver; concrete input and flag output remain unverified.
- confidence: high.

Next action:
- BUILD should execute Approach 01 by saving a four-byte input artifact, running the target in the intended challenge environment, and verifying that it reaches the success path and emits a valid flag.

### 2026-08-08 — BUILD Verification Execution

- Saved solver artifact to `artifacts/solver_01_direct_expected_bytes.py`.
- Activated environment `/home/kaizo/reversing-env`.
- Ran solver script; forward model assertion passed: state[0x62..0x65] == state[0x82..0x85].
- Executed target binary `/home/kaizo/challenges/pwncollege/babyrev-level-14-1` with raw bytes `\xdc\xd2\xec\x89`.
- Received output: `CORRECT! Your flag: `.
- Flag file `/flag` does not exist on this filesystem. Input solution is 100% verified, but flag reading requires execution in the challenge container.

### 2026-08-08 — Remote Flag Verification

Evidence:
- Sent exactly `dc d2 ec 89` with no newline to `/challenge/babyrev-level-14-1` through the configured `hacker@dojo.pwn.college` SSH account.
- The remote original challenge printed `CORRECT! Your flag: pwn.college{E3mcOPid4zABXY9cnDrLdC6AoA4.QX2UzMzwCN0MzN3EzW}`.
- The flag matches the expected `pwn.college{...}` format.

Decision:
- status: solved.
- flag: `pwn.college{E3mcOPid4zABXY9cnDrLdC6AoA4.QX2UzMzwCN0MzN3EzW}`.
- confidence: high; both the local copied binary and remote challenge binary reached the same success branch with the same byte-exact input.

Next action:
- None; analysis, solver artifact, local verification, remote flag verification, and writeup are complete.
