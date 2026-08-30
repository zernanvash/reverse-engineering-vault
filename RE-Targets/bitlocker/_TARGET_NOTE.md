---
target: biblocker_5d741069dd2afdda
sha256: 8d0b4c30c859bc42e15d455ec82efda572f8b9e35912eda83b3a03b45b4571bb
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x2d90
stripped: false
protections:
  pie: true
  nx: true
  canary: false
  relro: partial
entropy_status: normal
logic_type: anti-debug
confidence: high
status: solved
flag: "kaspersky{s1gn4l5_pr0v1d3d_tPm_k1nd4_sus}"
---

## Analysis Log

### 2026-08-29 — Initial Triage & Anti-Debug Reverse Engineering

Evidence:
- Binary: `/home/kaizo/kapersky/rev/bitlocker/biblocker_5d741069dd2afdda`
- Format: ELF 64-bit PIE executable, not stripped.
- The binary uses an anti-debugging and anti-tamper structure:
  1. `check_tracer` checks `/proc/self/status` for `TracerPid`. If non-zero, it writes a negative PID to `ptrace_status + 12`.
  2. `resolve_sigaction` dynamically looks up `sigaction` in `libc.so.6` using `sm_crc32_sigaction` to hash the `.text` section. If software breakpoints (`0xcc`) are set or `.text` is patched, CRC32 fails and `sigaction` is NOT resolved.
  3. `init` checks `ptrace_status + 12`. If non-zero, `sigaction` call is bypassed and the SIGSEGV handler is never installed.
  4. `main` contains an intentional invalid memory dereference (`movabs rsi, 0xa524f867b50; mov rax, [rsi]`) to trigger a `SIGSEGV` fault.
  5. When `SIGSEGV` fires, `segsegv_handler` calculates/decrypts the 64-bit key fragment using XTEA (32 rounds), updates `ucontext->uc_mcontext.gregs[REG_RAX]`, advances `RIP` over the faulting instruction, and resumes execution in `main`.
- Decryption flow:
  - `derived_key` is calculated as `sha256(password)[0..15] ^ sha256(password)[16..31]`.
  - `derived_key XOR X` is compared against `target_key` (`0x8670`).
  - `fs_img` (encrypted squashfs image between `0x2138` and `0x3148`) is decrypted using AES-128-CBC with `derived_key` and IV `blablablablablab`.

Decision:
- Executed GDB with hardware breakpoints (`BP_HARDWARE_BREAKPOINT`) to avoid modifying `.text` memory (preserving the `.text` CRC32 hash).
- Dynamically cleared `ptrace_status` memory at `check_tracer+17`, `init`, and `main+43`.
- Reached `main+107` under GDB, extracted `derived_key XOR X`, computed `X` and `derived_key_correct`.
- Decrypted `decrypted_fs.sqsh` using AES-128-CBC and unpacked squashfs to extract `flag.txt`.

Flag: `kaspersky{s1gn4l5_pr0v1d3d_tPm_k1nd4_sus}`
