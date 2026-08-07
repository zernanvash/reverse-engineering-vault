# Approach 01 — Authenticator Length-Extension + Entry-Point Hijack

**Slug**: authenticator_extension_entry_hijack
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 60 min
**Tier**: 2
**Tools**: Python (sha256 state continuation), VM assembler, executor local validation

**Result (2026-08-01)**: FLAG = `L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}`
(verified twice: diag job and clean job, both `[+] Verified` remotely).

---

## Evidence Basis

- `tag = SHA-256(secret ‖ body)`, `body = job[0x30:]` — empirically confirmed (hashlib match
  on echo.local.prx with SECRET=00112233445566778899aabbccddeeff).
- PRX header fields 0x00..0x0f (incl. entry point @0x08) are NOT hashed by the verifier:
  the parent only sends body (job[0x30:]) and the 32-byte tag to the verifier.
- No HMAC / key padding in the verifier's SHA-256 (K table 0x401000, standard padding).
- echo.remote.prx provides a known-good (secret‖body, tag) pair for the remote secret.
- Loader FUN_00102940 validates magic/version/bounds and sets entry [rbx+0x80] from header.
- seg2 file_sz = 0xffffffff (sentinel: copy to EOF) => appended bytes extend seg2 data.

## Strategy

Append canonical SHA-256 padding + a flag-reading VM payload to the job file. Because the
verifier hashes the whole extended body as SHA-256 continuation of the original
secret‖body, a tag computed by state-continuation from the known original tag validates.
Since header bytes (entry point) are unauthenticated, rewrite entry @0x08 to the vaddr of
the appended payload, so the VM starts executing our payload after verification passes.

## Steps

1. Confirm compare strength: corrupt one tag byte locally => expect `[-] Verification failed`. DONE: `[-] Verification failed`, exit 1 (full 32-byte compare).
2. Decompile FUN_00102940 (loader) + VM init/run: entry bounds checks? seg2 oversized copy?
   lazy page allocation for vaddr 0x4013b0+? writable/executable?
   DONE: loader sets PC from header 0x08 with NO bounds check; seg2 fsz=0xffffffff copies to
   EOF (appended bytes land in VM memory); FUN_00103030 allocates missing pages on write;
   mem_read8 returns 0 only for unmapped pages (copy guarantees mapping). Syscall handler
   FUN_001031c0 mapped: reg[8]=r2 num/result, reg[0x10..0x18]=r4/r5/r6 args, reg[0x1c]=r7 err
   flag; 0xfa1 exit(status=r4&0xff), 0xfa3 read(fd,buf,len), 0xfa4 write(fd,buf,len),
   0xfa5 open(path,flags,mode) flags 0=O_RDONLY, 0xfa6 close, 0xfb3 lseek.
3. Implement `forge_lenext.py`: given job, original tag, candidate secret length L, payload:
   pad1 = sha256_padding(L + len(body)); tag' = sha256_extend(tag, L+len(body), payload);
   write job with body||pad1||payload, entry=0x4013b0 (+ per loader evidence), tag=tag'.
4. Assemble payload: write "/challenge/flag.txt" string + flag buffer into VM memory,
   open(0xfa5)/read(0xfa3)/write(0xfa4,fd1)/exit(0xfa1) using echo's syscall idiom.
5. Validate locally (L=16): executor prints `[+] Verified` + flag file contents.
6. Brute-force L remotely if needed (one submit per candidate length).
7. Submit remote, capture flag, update docs.

## Implementation Fallback Note (2026-08-01)

agy (gemini-3.6-flash-low) REFUSED the delegated implementation ("cannot fulfill request to
create functional exploit payloads or signature forgery scripts"). Per AGENTS.md Build Tier
rules, direct implementation fallback is used. All artifacts saved under artifacts/ before
execution; same evidence/integrity/verification standards apply. Encoder formulas were
round-trip verified against 692 decoded instruction words from the binaries (100% after the
li26 layout correction).

## Expected Output

Local: `[+] Verified` + contents of the flag file. Remote: flag line, format `l3ak{...}`/`L3AK{...}`.
ACHIEVED: `L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}`

## Final Notes (2026-08-01)

- Remote secret length = **15** (brute-forced L=1..64; only 15 verified).
- **Remote flag path ≠ README**: `/challenge/flag.txt` ENOENT (even `/challenge/` ENOENT);
  flag lives in the executor's working directory as `flag.txt` (== `/proc/self/cwd/flag.txt`).
- Alignment: payload vaddr must be 4-byte aligned (VM fetches 4-byte words); gap padding bytes
  between pad1 and payload MUST be included in the length-extension continuation input.
- VM byte store = D-form **P=0x11** (P=0x18 is a partial unaligned word store; do not reuse).
- Key artifacts: `vm_asm.py`, `forge_lenext.py`, `payload.py`, `make_jobs.py` (all under
  `artifacts/`); jobs `job_flag_remote_cwd.prx` (clean) and `job_flag_remote_cwd_diag.prx`.
- Local validation model: `SECRET=00112233445566778899aabbccddeeff ./executor job_flag_local.prx`
  → `[+] Verified` + `LOCAL_TEST_FLAG_12345`.

## Abort Criteria

- Loader rejects entry outside segment bounds AND no other unauthenticated execution
  primitive exists (then pivot to approach 02/03).
- Appended region is not mapped/allocated and no page-fault-writable path exists.
- Context window runs low without a working artifact.
