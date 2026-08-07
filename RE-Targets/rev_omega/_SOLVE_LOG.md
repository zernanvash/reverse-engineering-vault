# SOLVE LOG — rev_omega

**Binary**: /home/kaizo/challenges/l3akCTF/rev_omega/executor
**SHA256**: ab7bad24474190cf69ebd59db294f58cb57544cf793ab01b650ef379910a7ddf
**Status**: SOLVED
**Flag**: L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}
**Last Updated**: 2026-08-01

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | authenticator_extension_entry_hijack | SOLVED | approaches/approach_01_authenticator_extension_entry_hijack.md |
| 02 | verifier_weak_compare | PENDING | approaches/approach_02_verifier_weak_compare.md |
| 03 | verifier_vm_bug | PENDING | approaches/approach_03_verifier_vm_bug.md |

---

## Handoff Notes

> Written at the end of each BUILD session. Read this before starting the next one.

- **SOLVED 2026-08-01. Flag: `L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}`**
  (verified twice: diag job `[+] Verified` + fd=3/n=0x37 + content; clean job `[+] Verified` + flag line).
- Complete chain: (1) entry @0x08 unauthenticated; (2) tag = SHA-256(secret‖body) with
  remote secret length **L=15** (brute-forced 1..64, only 15 passed); (3) length-extension
  forge tag' over body‖pad1‖gap‖payload; (4) payload = straight-line VM code
  open("flag.txt")→read→write→exit appended to file, entry = payload vaddr (4-byte aligned);
  (5) submitted as one base64 line over TLS to omega.instances.ctf.l3ak.team:1337.
- **Deployment fact (differs from README)**: `/challenge/flag.txt` does NOT exist remotely
  (ENOENT, and `/challenge/` itself ENOENT). The flag is in the executor's **working
  directory**: `flag.txt` (relative) == `/proc/self/cwd/flag.txt` (fd 4). `/etc/passwd`
  opens fine (control). Use relative `flag.txt` for any follow-up.
- VM encoding note for future targets: **stb is D-form P=0x11** (FUN_00102d50 byte store).
  P=0x18 is a *partial unaligned word store* (FUN_00101b80) — mislabeled in early notes;
  both decode as "stb" in vm_disasm text but only P=0x11 stores a single byte.
- Loader: entry from header NOT bounds-checked; seg2 fsz=0xffffffff copies to EOF; appended
  bytes land at vaddr 0x401000 + (size-0x270) via lazy 4KiB page allocation; VM high-water
  rouded to page. Payload vaddr must be 4-byte aligned (VM fetches 4-byte words) — gap bytes
  MUST be included in the length-extension continuation, not just the file.
- Local validation: `SECRET=00112233445566778899aabbccddeeff ./executor <job>` — forged jobs
  reproduce `[+] Verified` and print LOCAL_TEST_FLAG_12345 (path /tmp/opencode/flag.txt).
- Echo PRX: entry 0x4001f4; seg1 vaddr 0x400000 (0x220); seg2 vaddr 0x401000, file_off 0x270,
  file_sz 0xffffffff (to EOF), mem_sz 0x3a0. File size 0x610 (1552 B).

---

## Evidence Summary

Consolidated facts established across all attempts. Append; never overwrite.

- 2026-08-01: PRX format: magic "PRX\0" @0x00, version @0x04, entry @0x08, flags @0x0c,
  tag @0x10 (32B), descriptors @0x30 (16B each), bytecode @0x50, strings @0x270.
- 2026-08-01: echo.local.prx vs echo.remote.prx differ ONLY in bytes 0x10..0x2f (the tag).
- 2026-08-01: tag = SHA-256(secret ‖ body), body = job[0x30:]; confirmed by hashlib match.
- 2026-08-01: verifier.prx = embedded PRX at executor .rodata 0x4500 (0xa80 B, sha256 prefix 75f82b66...).
- 2026-08-01: VM encoding recovered (decompile-verified): u32 LE words, opcode P=(W>>11)&0x3f;
  X-form S=W&0x3f, rS=(W>>6)&0x1f, rB=(W>>17)&0x1f, rA=(W>>22)&0x1f, const shift c=(W>>24)>>3;
  imm16=(W&0x3f)|(((W>>27)&0x1f)<<6)|(((W>>17)&0x1f)<<11); li26=((W>>0x1b)<<6)|(W&0x3f)|((W>>1)&0x3e00000)|((W&0x7c0)<<10)|((W>>6)&0xf800);
  branch target = (PC+4)&0xf0000000 | (li26<<2); rel branch target = PC+4+imm16*4.
- 2026-08-01: Branch ops: case 4 = bne rA,rS; 0x30 = beq; 0x12 = blez; 0x33 = bgtz;
  case 1 = sign test (+~rA for W&0x40, +LR save for W&0x400).
- 2026-08-01: X-form ops: 3/0x31 add, 4/0x1d sub, 8 mullw, 0xb divw, 0xc mulhwu, 0x10 cmpw,
  0x11 sc, 0x17 nor, 0x18 srw, 0x19 sraw, 0x1a mfhi, 0x1c cmplw, 0x1e mtmq, 0x1f srwi,
  0x22 mtrm, 0x26 slw, 0x29 jr, 0x2d srawi, 0x30 blrl, 0x32 and, 0x33 divwu, 0x36 mflo,
  0x37 xor, 0x3a slwi, 0x3b or; 0x02 trap = halt (exit status 0x85); D-forms:
  8/0x27 lwz, 0xa lhz, 0xd/0xf/0x1c logic-imm, 0xe/0x34/0x3c lbz, **0x11 stb (byte store)**,
  0x1e lis, 0x21/0x3e stw, 0x25/0x35 addi, 0x2a lha, 0x31 sth, 0x37 cmplwi, 0x3d cmpwi;
  P3 = b, P0x32 = bl (LR=PC+8). P=0x18 = partial unaligned word store (NOT stb).
- 2026-08-01: Syscalls (r2=n, args r4,r5,r6; ret r2, error flag r7/reg+0x1c): 0xfa1 exit,
  0xfa3 read, 0xfa4 write, 0xfa5 open, 0xfa6 close, 0xfb3 lseek; default errno 38.
- 2026-08-01: Verification protocol: parent pipes [u32 secret_len][secret][u32 body_len=job_size-0x30][body=job[0x30:]][32B tag] to child running embedded verifier; exit 0 => [+] Verified; then parent loads+executes the job.
- 2026-08-01: VM context: page-table base +0x90; 64-bit PC (+0x20/dword +0x21); LR +0x7c;
  state +0xa4 (0=run,1=halt), exit status +0xa8; host syscalls translate VM addresses via page table.
- 2026-08-01: File-offset <-> Ghidra-address: addr = file_offset + 0x100000 (verifier at 00104500).
- 2026-08-01: Loader FUN_00102940: PC set from unauthenticated header entry @0x08, NO bounds
  check; seg2 fsz=0xffffffff sentinel => copy to EOF; lazy 4KiB page allocation
  (FUN_00103030 mem-copy, FUN_00102d50 mem-write8; mem_read8=0 for unmapped pages).
- 2026-08-01: Verifier compare is FULL 32-byte OR-accumulate (constant-time, no weak compare);
  one corrupted tag byte => `[-] Verification failed`, exit 1 (local).
- 2026-08-01: Remote protocol: TLS-only omega.instances.ctf.l3ak.team:1337, banner
  `== PRX job executor ==`, submit one line of base64; `[-] invalid base64` on garbage;
  `[-] Verification failed` on bad tags; `[+] Verified` (stderr) on success; stdout captured too.
- 2026-08-01: **Remote secret length = 15** (L=1..14,16 all failed; only 15 verified).
- 2026-08-01: Remote flag NOT at /challenge/flag.txt (ENOENT; /challenge/ ENOENT; /, /etc/passwd,
  /proc/self/cwd/flag.txt, flag.txt, ./flag.txt all OPEN OK) => flag lives in executor CWD as
  "flag.txt". Flag content = 55 bytes ending '}'.
- 2026-08-01: VM syscall diag technique proven: stb r2,0(r19)/stb r7,1(r19) + write(1,r19,2)
  reports [res&0xff, err] per syscall; local: fd=3,err=0; n=22; remote: open flag.txt -> 03 00,
  read -> 37 00 (55 bytes).
