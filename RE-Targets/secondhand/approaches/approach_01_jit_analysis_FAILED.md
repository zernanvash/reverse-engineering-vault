# Approach 01 — JIT Analysis — FAILED

**Original Plan**: approaches/approach_01_jit_analysis.md
**Date**: 2026-07-26
**Time Spent**: extensive
**Failure Reason**: JIT 8-byte path is a decoy; the SplitMix64 PRNG seed produces non-printable output

---

## What Was Done

### Commands Run

- Full binary triage (file, sha256sum, strings, checksec via pwntools)
- Disassembly of JIT validation function, mmap_wrapper, JIT payload dispatcher, flag generation
- Decoded JIT payload (38 bytes from 0x402560..0x402585 via ROL3 + XOR-table)
- Verified JIT payload implements: `~(ROL(rdi ^ MASK, 17) * MUL)`
- Found special case constant `0xb8491337c0debabe`
- Inverted JIT equation to find unique seed `0x28382610e12ce80f`
- Verified SplitMix64 PRNG implementation (delta, R9, R8 constants correctly extracted)
- Created patched binary (NOP at 0x401de3 to force JIT special case) and tested flag output
- Verified dispatcher entry for length=8 (offset 6 → 0x401dd6) has no r8 init, making non-special-case hash computation broken

### Scripts Used

- `artifacts/jit_invert.py` — Compute inverse of JIT equation
- `artifacts/verify_seed.py` — Verify seed produces JIT target and analyze PRNG output

### Ghidra / GhidraMCP Queries

- Full JIT validation function at 0x401a40 reconstructed
- mmap_wrapper at 0x401c50 traced
- Dispatcher jump table at 0x401d90 mapped
- Flag generation at 0x401ab0 (SplitMix64 + XOR with ciphertext at 0x402520)

---

## Evidence Discovered During This Attempt

- JIT payload implements `~(ROL(x ^ 0xa5a5a5a5deadbeef, 17) * 0x1000001b3)` (38 bytes)
- Special case constant: `0xb8491337c0debabe`
- Dispatcher for length=8 skips `movabs r8` — no r8 initialization in non-special-case path
- SplitMix64 delta=`0x9e3779b97f4a7c15`, R9=`0xbf58476d1ce4e5b9`, R8=`0x94d049bb133111eb`
- Ciphertext at 0x402520: 21 bytes, `.rodata` (R-only segment)
- For seed `0x28382610e12ce80f`, PRNG output produces non-printable flag bytes
- Narrative hints ("honest take got cut", "start from the inner crease") suggest the JIT path is the decoy

---

## Why It Failed

The JIT path is intentionally a decoy. The 8-byte input that triggers the special case produces non-printable output from SplitMix64. The challenge narrative confirms this: "what is playing is the version we agreed to air, not the version that happened."

---

## What Not to Repeat

- Do not spend more time on the JIT 8-byte path — it is confirmed as a dead end
- Do not attempt to solve the non-special-case hash equation (r8 is not initialized, hash is broken by design)

---

## Intelligence for the Next Approach

- The real solution is in the narrative path: 28-byte b_roll checksum at 0x401370
- b_roll uses `ROL3((input[rdx] + esi) & 0xff) ^ (ecx & 0xff) == expected[rdx]`
- expected bytes at 0x402040 are the target — invert to find the 28-byte input = flag
- threat_level_midnight at 0x4014f0 implements a custom AES-like SSE decryption (also a narrative path, not flag-printing)
- The flag is the CORRECT INPUT to the b_roll function, not output printed by the binary
