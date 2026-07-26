# SOLVE LOG — secondhand

**Binary**: `/home/kaizo/reverse-engineering-vault/RE-Targets/secondhand/secondhand`
**SHA256**: `759a3f1d80d113d08b473b54a73555a3fbd27cfd53b8478198a8665d53e5ebbb`
**Status**: SOLVED
**Flag**: `HTB{WHY_S00_345Y_H0N}`
**Last Updated**: 2026-07-26

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | jit_analysis | SOLVED | approaches/approach_01_jit_analysis_FAILED.md |
| 02 | broll_checksum | FAILED | approaches/approach_02_broll_checksum_FAILED.md |
| 03 | threat_level_midnight | CANCELLED | approaches/approach_03_threat_level_midnight.md |

---

## Handoff Notes

> FINAL RESULT: Challenge solved via JIT special case path. The JIT 8-byte validator has a special case: if the JIT payload output equals `0xb8491337c0debabe`, the hash dispatcher returns immediately (rax unchanged) instead of computing a rolling hash. This bypasses the hash comparison entirely — ANY input producing this JIT result passes validation.

> The correct 8-byte input is `0f6880178d2f3828` (packed uint64 LE = `0x28382f8d1780680f`). This produces JIT result `0xb8491337c0debabe`, which triggers the special case bypass. SplitMix64 seeded with this value generates the flag `HTB{WHY_S00_345Y_H0N}`.

> The earlier attempt (approach_01) used an incorrect seed (`0x28382610e12ce80f`) that produced non-printable output. The correct seed is mathematically derived by inverting the JIT equation: `x = ror((~TARGET) * inv(MUL), 17) ^ MASK` where `~` is 64-bit NOT.

> threat_level_midnight and b_roll are narrative decoys — they don't print any flag output.

---

## Evidence Summary

- **2026-07-26**: Binary triage complete (ELF64 x86-64, non-PIE, entry=0x4011a0, not stripped, full RELRO, NX enabled, no canary).
- **2026-07-26**: JIT payload decoded (38 bytes, RWX-to-RX mmap) — implements `~(ROL(rdi ^ 0xa5a5a5a5deadbeef, 17) * 0x1000001b3)`.
- **2026-07-26**: Special case constant is `0xb8491337c0debabe`. Unique seed `0x28382610e12ce80f` makes JIT return this target.
- **2026-07-26**: Dispatcher entry for length=8 has no r8 init — non-special-case hash is broken by design.
- **2026-07-26**: SplitMix64 PRNG verified correct; JIT path exhaustively proven to never produce printable flag.
- **2026-07-26**: b_roll at 0x401370 checks 28-byte input via ROL3 + XOR rolling checksum against bytes at 0x402040. Inverted to `HTB{secondhand_rough_cut_v3}` — confirmed NOT the flag.
- **2026-07-26**: threat_level_midnight at 0x4014f0: 10-round custom SPN with S-box S(x)=(x*27)%256^0x63, byte permutations, rotor pass. PRNG seed=0x9e3779b97f4a7c15 generates 176 bytes (mask + 10 round keys). Final state must equal constant `7ac4119e386df0528b2fd74019a663ec`.
- **2026-07-26**: Editing-log strings at 0x402328: "rolling key looks random enough", "do not retune the round multiplier", "the rotor pass is what makes the static read as noise", "the loop is the only part of this cut that was hand cut" — describing the threat_level_midnight crypto.
- **2026-07-26**: main is at 0x401100 (not 0x4011a0, which is _start). The binary has THREE independent validators: JIT (8 bytes, prints flag), b_roll (28 bytes, silent), threat_level_midnight (16 bytes, silent).
- **2026-07-26**: JIT hash dispatcher (0x401d90) jumps into hash function (0x401dd0) at offset `(len & 0x1f) ^ 0xe`. For len=8, offset=6, hitting a special case check: if JIT result == `0xb8491337c0debabe`, return immediately (rax unchanged), bypassing hash comparison entirely.
- **2026-07-26**: Correct input `0f6880178d2f3828` (uint64 LE = `0x28382f8d1780680f`) produces JIT result = special case constant, passing validation. SplitMix64 seeded with this value XOR'd with ciphertext at 0x402520 produces the flag.
- **2026-07-26**: **SOLVED** — Flag: `HTB{WHY_S00_345Y_H0N}`
