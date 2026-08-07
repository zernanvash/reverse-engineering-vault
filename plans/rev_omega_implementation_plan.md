# Implementation Plan — Omega (l3akCTF rev_omega)

**Target**: `/home/kaizo/challenges/l3akCTF/rev_omega/executor`
**SHA256**: `ab7bad24474190cf69ebd59db294f58cb57544cf793ab01b650ef379910a7ddf`
**Server**: `ncat --ssl omega.instances.ctf.l3ak.team 1337`
**Flag location**: `/challenge/flag.txt` (on server, inside the executor's sandbox)
**Status**: IN_PROGRESS
**Approach (this session)**: authenticate-bypass + VM job construction (one approach per session)

---

## 1. Target Summary

| Item | Value |
|---|---|
| Format | ELF64, x86-64, PIE, dynamically linked, **stripped** |
| Protections | Full RELRO, Canary, NX, PIE, FORTIFY, CET (IBT/SHSTK) |
| Size | 26,760 bytes |
| Role | Job executor: loads `.prx` jobs into a custom 32-bit VM and runs them |
| Sample jobs | `echo.local.prx` (1,552 B), `echo.remote.prx` (1,552 B) |
| Local run | `SECRET=00112233445566778899aabbccddeeff ./executor echo.local.prx` |
| VM type | 32-bit register VM, 32 GPRs + special regs, 1 MiB paged memory |

**Observed**: `echo.local.prx` and `echo.remote.prx` are byte-identical except for the
32-byte field at file offsets `0x10..0x2f` (the **authenticator tag**). Everything else,
including entry point `0x4001f4` and the compiled program, is identical. The tag must be
computed from a server-side secret: this is the central constraint to defeat.

---

## 2. Evidence Gathered (read-only static triage)

### 2.1 PRX format (from `echo.*.prx` + loader disassembly)

```
+0x00  magic "PRX\0"
+0x04  version = 1
+0x08  entry point (u32, VM address)         -> 0x4001f4 in samples
+0x0c  flags/u32 (0 in samples)
+0x10  authenticator tag (32 bytes)          <- the only difference local vs remote
+0x30  segment descriptors (16 bytes each):
        seg1: file_off=0x50, vaddr=0x400000, file_sz=0x220, mem_sz=0x220
        seg2: file_off=0x270, vaddr=0x401000, file_sz=0xffffffff->to EOF, mem_sz=0x3a0
+0x50  VM bytecode (first segment)           (PowerPC-like encodings visible: "3a 30 00 00" = ori r17,r17,0 style)
+0x270 strings + second segment              ("echo server v1.0", ANSI colors, "/quit", "goodbye.")
```

- The loader (`0x2940`) validates magic `PRX\0`, version 1, enforces segment bounds
  against the total file size, copies segments into VM memory, sets entry point
  `[rbx+0x80]` and stack `[rbx+0x98]` (page-rounded).
- Sample VM opcodes are 4-byte big-endian-ish words with a PPC flavor
  (`3a300000`, `3b300a01`, `81a98101`, `7c24befc` …), matching the constant
  PPC-style instruction groups (`0x7c`, `0x80`, `0x81`, `0x94`, `0x3a`, `0x3b`).

### 2.2 Executor structure (from `objdump` of the stripped PIE)

| ELF addr | Role |
|---|---|
| `0x15c0` | `main`: argc check, `getenv("SECRET")` or `.env` file parse (`SECRET=`), hex decode, job load |
| `0x16f3`+ | parent: `pipe()` + `fork()`; child at `0x191e`; verification protocol below |
| `0x2940` | PRX image loader (magic/version/segment checks, VM memory copy) |
| `0x2870` | VM state init (`0x60000000` flag, page table alloc at `0x90`, stack, 0x80 fields) |
| `0x1c60` | VM dispatch loop (reads `[rbx+0xa4]` PC, decodes opcode) |
| `0x4000` | dispatch jump table (relative offsets to each opcode handler) |
| `0x31c0` | syscall handler: dispatches VM opcodes `0xfa1..0xfb3` to host calls |
| `0x2d20` | `mem_read8` / `0x2d50` `mem_write8` / `0x2dd0` `mem_write16` / `0x2e80` `mem_read32` / `0x2ed0` `mem_write32` (paged 4 KiB table at `[vm+0x90]`) |
| `0x3030` | `mem_copy_to_vm(src, vaddr, len)`; `0x30e0` `mem_copy_from_vm`; `0x3130` vm_memset |
| `0x35c0` | `vm_run(prx_buf, size) -> exitcode` (init, load, run, free) |
| `0x31c0` | syscall table: `0xfa1 lseek`, `0xfa2 exit`, `0xfa4 read`, `0xfa5 write`, `0xfa7 open`, `0xfa8 close`, `0xfa9 ioctl`, `0xfaa putchar` (string), `0xfab sysinfo`, `0xfac usleep`, `0xfad getchar`, `0xfae gettimeofday`, `0xfaf gethostname`, `0xfb0 uname`, `0xfb1 mmap`, `0xfb2 munmap`, `0xfb3 mprotect` (from the 0x31c0 handler's 0xfa1..0xfb3 range check) |
| `0x4500` | **embedded verifier PRX** (0xa80 bytes in `.rodata`) — this is what validates the job tag |

### 2.3 Verification protocol (from `main` disassembly)

1. Parse `SECRET` (env var or `.env` file line `SECRET=...`, hex-decoded by `0x3660`).
2. `pipe()` + `fork()`:
   - **Child** (`0x191e`): `dup2(pipe_read, 0)`, close fds, `vm_run(embedded verifier PRX @0x4500, 0xa80)`, `_exit(al)`.
   - **Parent**: writes to the pipe:
     - `u32 secret_len` (4 bytes)
     - `secret` bytes
     - `u32 (job_size - 0x30)` (body length after 48-byte header)
     - job bytes from offset `0x30` (everything after the header)
     - the 32-byte authenticator tag from job offset `0x10`
3. `waitpid`; child must exit with status 0 and not via signal → else `[-] Verification failed`.
4. Only on success (`[+] Verified`) does the parent load and run the submitted job.

**Consequence**: we must make the embedded verifier accept our job. The verifier is
itself a VM program; the fastest path is to reverse it and find an authentication flaw.

---

## 3. Strategy (selected approach)

**Phase A — Recover the verifier algorithm (Ghidra-assisted).**
1. Start GhidraMCP (GUI, auto-starts UDS/TCP servers) and import `executor`.
2. Dump the embedded PRX at `.rodata:0x4500` verbatim.
3. Recover the full VM instruction encoding from the dispatcher `0x1c60` + handler
   disassembly: opcode field, register fields, immediate encoding, branch format,
   syscall encoding. Build a disassembler for the sample jobs and the verifier.
4. Disassemble the embedded verifier; reconstruct exactly which bytes it feeds into
   the tag computation, in which order, and which PRF/CRC/hash it implements
   (S-boxes already seen at `.rodata:0x4e80..0x4f7f`, 256 bytes — likely AES/CRC/PRF).

**Phase B — Authentication attack (pick the cheapest that holds).**
Candidate attacks, in order of preference (validated against local `SECRET`):
1. **Weak-check/prefix** — verifier only checks part of the tag → forge trivially.
2. **Secret recovery** — verifier leaks the secret (comparison oracle, prints it, or
   is invertible): recover server secret from `echo.remote.prx` tag.
3. **Hash/PRF length-extension or fixed-point** — extend or reuse a valid tag.
4. **Uncovered-byte tampering** — some bytes (e.g. body tail, descriptor mem_sz, or
   zero-fill regions) are not fed into the authenticator → modify them freely to add
   the file-reading payload while keeping the remote tag.
5. **Verifier VM bug** — e.g. the verifier computes over a length it doesn't bound and
   can be crashed into accepting (only pursue if 1–4 fail).

Validation rule: an attack is only accepted if it reproduces the *local* sample's tag
for `SECRET=00112233445566778899aabbccddeeff` (i.e. we can sign arbitrary local jobs)
and produces a *remote-valid* tag for our crafted job using only `echo.remote.prx` data.

**Phase C — Craft the flag-reading job.**
1. Disassemble `echo.remote.prx` fully → build a minimal VM assembler/encoder for the
   subset of instructions we need (immediate loads, store, load-addr, branch, syscall).
2. Build a new PRX from the remote sample's structure that:
   - loads the string `/challenge/flag.txt` into VM memory (unauthenticated region
     preferred, else authenticated region re-signed with the recovered method),
   - `open(0x4003...)` the path, `read()` into VM memory, `write(1, buf, n)`, `exit(0)`.
3. Preserve the entire header/segment layout and the remote tag byte-for-byte where
   possible; only modify the minimal set of bytes needed.

**Phase D — Verification & submission.**
1. Local: `SECRET=00112233445566778899aabbccddeeff ./executor <job>` → expect `[+] Verified` + our payload output.
2. Byte-diff the crafted job against `echo.remote.prx`; assert only intended changes.
3. Submit: `ncat --ssl omega.instances.ctf.l3ak.team 1337 < job.prx` (or interactive
   upload per server protocol); capture the flag line, e.g. `l3ak{...}`.
4. Update `_SOLVE_LOG.md` / `_TARGET_NOTE.md` and record the flag.

---

## 4. Concrete Steps

1. [x] AGENTS.md policy: RTK wrappers + GhidraMCP-first (done, committed pending).
2. [x] Static triage: hashes, `file`, `checksec`, strings, sections, PRX diff (done).
3. [ ] Start Ghidra (GUI) → confirm MCP instance in `ghidra_list_instances`.
4. [ ] `ghidra_import_file` executor into `crackmes` project (or headless server) + auto-analyze.
5. [ ] Recover VM encoding:
   - decompile dispatcher `0x1c60` + opcode table at `0x4000` (36 opcodes),
   - decompile syscall handler `0x31c0` and the 0xfa1..0xfb3 sub-handlers,
   - document instruction format: bits, register fields, immediates, branch targets.
6. [ ] Extract embedded verifier bytes `0x4500..0x4f80` (0xa80) to `artifacts/verifier.prx`.
7. [ ] Disassemble verifier with the recovered encoding; document control flow:
   - where it reads the pipe (fd 0) and in which order (len/secret/body/tag),
   - the exact byte ranges hashed and the transform used (S-box at 0x4e80, rounds, key schedule).
8. [ ] Implement Phase B attack in `artifacts/`:
   - `artifacts/forge.py` — given secret (local) or remote sample (remote), produce a tag;
   - validate: forge tag for `echo.local.prx` body == sample tag with local SECRET.
9. [ ] Build VM assembler (`artifacts/vm_asm.py`) + payload PRX (`artifacts/job_flag.prx`).
10. [ ] Local end-to-end: run executor on crafted job, confirm `[+] Verified` + flag file content (create a local `/challenge/flag.txt`-stand-in test path).
11. [ ] Remote submit via ncat SSL; capture flag; verify format (`l3ak{...}` or `L3AK{...}`).
12. [ ] Update docs: `RE-Targets/rev_omega/_SOLVE_LOG.md`, `_TARGET_NOTE.md`, approach file; save all artifacts.

---

## 5. Verification Requirements (must all hold)

- VM forward-model matches the binary: disassembly of sample jobs executed in a Python
  emulator reproduces `echo server v1.0` banner + echo behavior (or at least the syscall
  sequence matches statically).
- Local tag forge: `forge(echo.local.prx body, SECRET=00112233445566778899aabbccddeeff)` == bytes at `0x10..0x2f` of `echo.local.prx`.
- Crafted job verifies locally (`[+] Verified`) and runs: it must print the target file contents.
- No invented constants: every S-box/offset/length in the forge comes from the binary dump.
- Remote: flag string returned by the server, matches expected format.

## 6. Abort Criteria

- Verifier uses an unbroken keyed PRF with secret not recoverable and no forgeable
  byte range → write `*_FAILED.md`, log evidence, stop cleanly.
- Any step consumes > half the session budget without a working artifact → stop, write FAILED doc.
- Ghidra cannot be brought up within a reasonable time → fall back to pure objdump workflow (already complete enough to proceed).
