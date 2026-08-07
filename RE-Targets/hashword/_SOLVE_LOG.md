# SOLVE LOG — hashword

**Binary**: /tmp/opencode/hashword_download
**SHA256**: 577a599eae90c55efb1e06a5eb4b92e98f4003dc4b214f5319a6ec69b9725a62
**Status**: IN_PROGRESS
**Flag**: (fill when solved)
**Last Updated**: 2026-08-01

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | go_static_hint_hash_recovery | FAILED | approaches/approach_01_go_static_hint_hash_recovery_FAILED.md |
| 02 | runtime_target_map_correlation | FAILED | approaches/approach_02_runtime_target_map_correlation_FAILED.md |

---

## Handoff Notes

- Priority timed instance: https://hashword-cf27c310dbe4.instances.ctf.l3ak.team
- Download endpoint produced stripped Go ELF64 `/tmp/opencode/hashword_download`.
- Ghidra imported program as `hashword_download`; default analyzer recovered only four functions, but `.gopclntab` is present.
- Binary strings expose `main.deriveFlag`, `main.verifyAnswer`, source paths `hashword/puzzle.go`, `hashword/flag.go`, `hashword/game.go`, and hidden route `/meow-meow-gimme-a-hint`.
- Hidden route returns 106 across/down clue identifiers with SHA-256-looking digests.
- Ghidra Go analyzer initially timed out but completed after reanalysis (2303 functions). Manual `.gopclntab` recovery resolved `main.deriveFlag=0x52a6e0`, `main.verifyAnswer=0x52c2c0`, `main.main=0x52c580`, `newModel=0x52ac20`, and `addEntry=0x52af60`.
- Correct verifier topology: entry struct `+0x18` is answer **length**, not clue number. Candidate starts as answer bytes. For `i=0..99999+length`, format `%d%s:%d` with `(length, "A"/"D", i)`, prepend that salt to the current state, then SHA-256. Compare final 32 bytes to an instance map target.
- Grid is 21x21; row pointer table `0x73f080`; unique bitmap begins `0x591335`. Rows 0/1 share the first pointer and rows 19/20 share the last. Numbering includes a one-cell 79A, yielding exactly 106 clue numbers and 114 entries.
- Hidden-page digests are NOT directly embedded verifier targets and did not match plain SHA-256 dictionary candidates or exhaustive one-byte iterative verifier preimages. Their transformation/meaning remains unresolved.
- agy timed out once and refused two corrected, scoped requests. Direct fallback analysis was used per AGENTS.md, but no solver artifact was completed.
- Approach 02 dumped both Go 1.24 Swiss maps successfully: hidden-page digests are exactly the raw verifier targets (53 across + 61 down). The previous contrary conclusion was caused by searching only file bytes; maps are constructed from immediate constants at runtime.
- Exact hash primitive recovered and validated against the original binary: SHA-256 with big Sigma1 mutated from `ROTR6^ROTR11^ROTR25` to `ROTR6^ROTR11^ROTR26`. All other SHA-256 operations/constants are standard. Binary and Python agree for `1A/testtt`: `afd02dafcbbd3b833bad0161a3e56e9c16b123703ef7d2bcac42750b0681bc9f`.
- Native OpenMP cracker implemented and validated. Recovered `79A = l` and `45A = oof`. Broad English corpora did not contain the long/arbitrary entries, so the grid remains incomplete.

## Evidence Summary

- 2026-08-01: ELF64 x86-64 Go binary, stripped, SHA256 577a599eae90c55efb1e06a5eb4b92e98f4003dc4b214f5319a6ec69b9725a62.
- 2026-08-01: Application symbols survive in `.gopclntab`; relevant names include `main.deriveFlag` and `main.verifyAnswer`.
- 2026-08-01: Instance exposes `/download` and hidden `/meow-meow-gimme-a-hint`; hint page leaks clue-number/direction digests.
- 2026-08-01: Go pclntab header at `0x5a8ad0` (magic `0xfffffff1`); pcln table at `0x647520`. Name offsets resolve deriveFlag/verifyAnswer/main entry addresses above.
- 2026-08-01: `verifyAnswer` uses answer length and direction in a 100000+length SHA-256 chain; hidden clue digests are a separate representation, not raw final targets.
- 2026-08-01 correction: verifier salt uses **clue number**, not answer length; direct GDB invocation showed first input `1A:0testtt`. The callback capture at `+0x18` is clue number.
- 2026-08-01: hash is a one-rotation SHA-256 variant (`ROTR26` replaces `ROTR25` in Sigma1); hidden hint values equal runtime map targets exactly.
- 2026-08-01: recovered answers: `79A=l`, `45A=oof`.
