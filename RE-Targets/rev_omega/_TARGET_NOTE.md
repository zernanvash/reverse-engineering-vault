---
target: executor
sha256: ab7bad24474190cf69ebd59db294f58cb57544cf793ab01b650ef379910a7ddf
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x1960
stripped: true
protections:
  pie: true
  nx: true
  canary: true
  relro: full
entropy_status: normal
logic_type: vm
confidence: high
status: solved
flag: "L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}"
---

# TARGET NOTE — rev_omega (l3akCTF "Omega")

PRX job executor: validates a custom PRX container with SHA-256 authenticator, then runs
the job bytecode in a 32-bit PowerPC-like VM with scrambled instruction encoding.

## Analysis Log

### 2026-08-01 — Analysis Update (final)

Evidence:
- Source: GhidraMCP (FUN_001015c0 main, FUN_00102940 loader, FUN_00101c60 dispatcher,
  FUN_001031c0 syscall handler, embedded verifier PRX at .rodata 0x4500), local execution,
  remote TLS probing.
- Key facts:
  - tag = SHA-256(secret ‖ job[0x30:]); header 0x00..0x0f (entry @0x08) unauthenticated.
  - Plain SHA-256 → length extension; remote secret length brute-forced to 15.
  - VM: u32 LE words, P=(W>>11)&0x3f; scrambled imm16/li26; lazy 4KiB page allocation;
    seg2 fsz=0xffffffff copies appended bytes to EOF; entry NOT bounds-checked.
  - Syscalls: 0xfa1 exit, 0xfa3 read, 0xfa4 write, 0xfa5 open, 0xfa6 close, 0xfb3 lseek.
  - stb = D-form P=0x11 (P=0x18 is a partial unaligned word store).
  - Remote deployment: flag at CWD "flag.txt" (NOT /challenge/flag.txt per README).

Decision:
- entropy_status: normal
- logic_type: vm (custom VM) + crypto (SHA-256 authenticator)
- tools: GhidraMCP decompile/disasm, Python vm_asm/forge_lenext, openssl s_client, executor local validation
- block: length-extension over unauthenticated entry + appended VM payload
- confidence: high

Next action:
- DONE. Flag captured: L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}
  (two independent remote confirmations: diag job + clean job).

Solution summary:
- Rewrite entry @0x08 to payload vaddr (unauthenticated).
- Append SHA-256 canonical padding + gap (alignment) + straight-line VM payload
  (open("flag.txt") → read(fd,buf,512) → write(1,buf,n) → exit(0)).
- tag' = SHA-256 state continuation from original tag over body‖pad1‖gap‖payload.
- Submit as one base64 line over TLS to omega.instances.ctf.l3ak.team:1337.
- Artifacts: artifacts/vm_asm.py, forge_lenext.py, payload.py, make_jobs.py,
  job_flag_remote_cwd.prx (clean), job_flag_remote_cwd_diag.prx (diagnostic),
  probe_remote.prx / probe_remote2.prx (path discovery).
