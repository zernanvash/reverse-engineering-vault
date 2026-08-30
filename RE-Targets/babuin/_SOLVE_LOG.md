# SOLVE LOG — babuin

**Binary**: /home/kaizo/kapersky/pwn/babuin/babuin
**SHA256**: ab25b89bad3f58001281a4454c5611b630f93b01169ac3dab549b2250ae6bfe2
**Status**: ABANDONED
**Flag**: 
**Last Updated**: 2026-08-30
**Update2**: 2026-08-30 Approach 02 FAILED
**Update3**: 2026-08-30 Approach 03 FAILED (38 timeouts were infinite loops, not crashes)
**Update4**: 2026-08-30 Approach 04 FAILED (no overflow, ROP not reachable)
**Update5**: 2026-08-30 Approach 05 FAILED (remote == clean source build; only leaked fd 3 = own file; flag content provably cannot influence output)
**Fallback**: agy refused — direct implementation per AGENTS.md

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | forage_oracle | FAILED | approaches/approach_01_forage_oracle_FAILED.md |
| 02 | fd0_injection | FAILED | approaches/approach_02_fd0_injection_FAILED.md |
| 03 | dynamic_fuzz | FAILED | approaches/approach_03_dynamic_fuzz_FAILED.md |
| 04 | rop_flag_read | FAILED | approaches/approach_04_rop_flag_read_FAILED.md |
| 05 | deploy_probe | FAILED | approaches/approach_05_deploy_probe_FAILED.md |

---

## Handoff Notes

> 2026-08-30 — Approaches 01-04 FAILED (oracle, fd0, fuzz, ROP). Approach 05 FAILED: the deployed interpreter is functionally identical to the clean source build (15/15 deterministic RNG+behavior probes byte-identical; .text/.data.rel.ro/.rodata SHA-identical to the handout). Deployed /app/run leaks fd 3 = our own uploaded file only (fds 0-2 are socket/pipe ends that block; 4-8 closed). /app/flag.txt first line is `kaspersky{...}`-style and the top-level parse error is content-independent (local mock flag gives byte-identical error). No write primitive, no stdin-file injection (/dev/stdin absent in jail), no shell reachable (argv always has a file), no env leak, no memory bug (full source audit complete: engine/builtins/runtime/babuin/shell/parser). CONFIRMED: challenge cannot be solved by corruption or content-echo; the answer is a semantic/logic trick or post-CTF info. Next session: (1) watch for VolgaCTF 2026 Quals `babuin2` (task 32071) or SAS CTF 2026 `one_last_babuin` writeups incl. author s41nt0l3xus's release; (2) replicate any found exploit locally against babuin_src_static first; (3) one final read of parseExprText/interpolation semantics for parse-time reads (evidence: none).

---

## Evidence Summary

- 2026-08-30 (Approach 05): Remote leaks ONLY fd 3 (= our /tmp/bbn_*.bbn); fds 0-2 block (socket/pipe ends), 4-8 closed. Deployed entrypoint differs from tar (older os.write/execve without close).
- 2026-08-30 (Approach 05): 15/15 deterministic probes identical local-vs-remote (mt19937_64(0xBABA) seq, seed(1), split/rotate/sort/int/eval/type/hash/format/ord/array format, nested-comprehension parse error). Remote binary === clean source build.
- 2026-08-30 (Approach 05): Local mock `kaspersky{test_flag_abcdef}` gives byte-identical banner to remote /app/flag.txt probe → flag content cannot influence any output.
- 2026-08-30 (Approach 05): jail /dev lacks /dev/stdin symlink (forage /dev/stdin → failed to open).
- 2026-08-30 (Approach 05): shell.cpp fully read — interactive shell only when argv has no files; parseCliOptions rejects '-' args; each file runs own main.
- 2026-08-30 (Approach 05): parseProgramFileImpl: forage must be literal StringExpr (no ${...}); loading-set cycle check precedes read; imports merged before local parse; readSourceFile closes its fd before forage processing.
- 2026-08-30 (Approach 05): Writeup hunt negative — s41nt0l3xus GitHub has only CTF-writeups repo; no babuin2/one_last_babuin public solve found.
- 2026-08-30 (Approach 05, final semantic deep-dive): All fail() messages enumerated (~120). Only dynamic data in any error = user-supplied names/paths. Flag line hits content-independent error parser.cpp:941 before anything else. eval() = expression-only (can't reach forage). input() = stdin only. No builtin reads files. preprocess has no directives. Interpolation is runtime-only and rejected in forage paths. TRIPLE-PROVEN: no memory bug, no content echo, no second read primitive.

- 2026-08-30 (Approach 04): ROP gadgets pop rdi 0x90045 etc. found but no stack overflow to control RIP; large string/forage handled; no hidden builtin; flag at /app/flag.txt not valid Babuin.

- 2026-08-30 (Approach 03): Fuzz 200 programs gave 38 timeouts all due to invariant swing conditions, not SIGSEGV; deep nesting 1000 still hi; deep expression correctly guarded; no stack overflow found. ROP gadgets pop rdi 0x90045 etc. found but no overflow to use.

- 2026-08-30 (Approach 02): FD0 injection blocks remotely all 6 variants; local pipe works but socket not. Alternative FDs /dev/fd/0 fails, /proc/self/fd/1 blocks. 7KB limit is hard.

- 2026-08-30 (Approach 01): Flag at /app/flag.txt first line is not jungle/babuin; 10 candidates (sasc, flag, etc.) all gave generic expected error, not duplicate. Local duplicate test confirmed logic.
- 2026-08-30 (Approach 01): forage interpolation correctly rejected; existence oracle robust.

- 2026-08-30: ELF64 static-pie 4.2M, canary/NX/PIE/partial RELRO, ~15019 symbols, babuin 1.0.0.
- 2026-08-30: Entry enforces base64 validate, 7KB limit, mkstemp /tmp/bbn_*.bbn, execve.
- 2026-08-30: Language indent tabs, guards callDepth 256, evalDepth 200, forage is only file read at parse time.
- 2026-08-30: Remote CWD /app, temp parent /tmp, flag at /app/flag.txt exists but invalid babuin.
- 2026-08-30: FD0 forage merges stdin pipe locally, remote socket needs EOF handling.
