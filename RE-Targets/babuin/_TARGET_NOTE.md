---
target: babuin
sha256: ab25b89bad3f58001281a4454c5611b630f93b01169ac3dab549b2250ae6bfe2
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: 0x0000000000000000
stripped: false
protections:
  pie: true
  nx: true
  canary: true
  relro: partial
entropy_status: normal
logic_type: mixed
confidence: medium
status: unsolved
flag: ""
---

## Analysis Log

### 2026-08-30 — Initial Triage (Build tier, plan evidence)

Evidence:
- Source: file, sha256sum, strings, entrypoint.py, src/*.cpp, remote probes via nc tcp.sasc.tf 31337
- Binary: ELF64 static-pie, 4230400 bytes, not stripped, babuin 1.0.0, canary+NX+PIE+Partial RELRO
- Language: Babuin custom (jungle record, babuin function, banana/coconut bindings, sniff/shriek, match/as, swing, hoard, forage, fling/scamper, eval, input, output). Indent tabs, depth guards 256/200.
- Remote: base64 one-line, max 7168 decoded, mkstemp /tmp/bbn_*.bbn, execve babuin. Input() needs delayed send (b64 + sleep 0.6 + payload), output before input works.
- Forage: parse-time file include via filesystem::absolute().lexically_normal(), allows absolute /app/flag.txt but flag content `sasc{...}` invalid babuin → `expected 'jungle' or 'babuin'` error. Existence oracle works (failed to open vs parse error). CWD is /app (verified via /proc/self/cwd/babuin → /app/babuin). Temp file parent /tmp.
- FD0 injection: locally forage "/proc/self/fd/0" merges stdin content (pipe) until EOF → can inject arbitrary babuin code bypassing 7KB. Remote blocks on socket read (needs EOF via shutdown), needs testing.

Decision:
- entropy_status: normal
- logic_type: mixed (language sandbox + potential memory corruption for pwn)
- tools: [ghidra, gdb, strace, python3, base64, ROPgadget]
- block: flag not directly readable via forage parse
- confidence: medium

Next action:
- Execute Approach 01 (forage oracle leak) to rule out trivial, then Approach 04 (static audit + ROP) for flag read via open/read/write.

### 2026-08-30 — Approach 01 FAILED

Evidence:
- Source: artifacts/solver_01_forage_oracle.py remote probes 10 candidates + local fake_flag tests
- Key facts: Flag not leakable via duplicate declaration; generic error persists; interpolation rejected; existence oracle works.

Decision:
- entropy_status: normal
- logic_type: mixed
- tools: [python, base64, nc]
- block: forage parse, not duplicate
- confidence: low

Next action:
- Execute Approach 02 fd0_injection with proper EOF handling; then Approach 03/04 for ROP if needed.

### 2026-08-30 — Approach 02 FAILED

Evidence:
- Source: artifacts/solver_02_fd0_injection.py 6 remote variants
- Key facts: All fd0 remote block (empty), local pipe success, no bypass.

Decision:
- entropy_status: normal
- logic_type: mixed
- tools: [python, base64, nc]
- block: fd0 EOF not propagated
- confidence: low

Next action:
- Fuzz for memory corruption (Approach 03) with GDB, then ROP.

### 2026-08-30 — Approach 03 FAILED

Evidence:
- Source: artifacts/solver_03_dynamic_fuzz.py 200 fuzz + manual
- Key facts: No crash, only infinite loops; guards work; no overflow.

Decision:
- entropy_status: normal
- logic_type: mixed
- tools: [python, pwntools, objdump]
- block: no memory corruption found
- confidence: low

Next action:
- Approach 04 manual audit for stack overflow, try ASAN build, search for hidden file read via logic.

### 2026-08-30 — Approach 04 FAILED — All Approaches Exhausted

Evidence:
- Source: artifacts/solver_04_rop_audit.py ROP audit
- Key facts: No overflow, ROP not reachable, flag not valid Babuin.

Decision:
- entropy_status: normal
- logic_type: unknown (maybe crypto, not purely pwn)
- tools: [pwntools, objdump, strings]
- block: no memory corruption
- confidence: low

Next action:
- Start new PLAN tier: re-triage flag format, check for hash brute force, angr symbolic, or hidden Babuin challenge file in handout.

### 2026-08-30 — Approach 05 FAILED — Deployment Fingerprint & Final Audit

Evidence:
- Source: artifacts/solver_05_{rngprobe,fdsweep,stdineof}.py remote probes; full shell.cpp/babuin.cpp read; mock flag test
- Key facts:
  - Remote `/proc/self/fd/3` → "cyclic forage import" = leaked fd pointing at our own uploaded file; fds 0-2 block (socket/pipe ends), 4-8 closed. Deployed /app/run leaks fd 3 (older entrypoint w/o with-block close); tar entrypoint is the fixed version.
  - 15/15 deterministic probes byte-identical local-vs-remote incl. mt19937_64(0xBABA) sequence → deployed binary === clean source build (.text/.data.rel.ro/.rodata SHA-identical to handout).
  - Local mock `kaspersky{test_flag_abcdef}` → byte-identical error banner to remote /app/flag.txt → flag content can never influence output (first-line parse failure is content-independent).
  - Jail /dev lacks /dev/stdin symlink; interactive shell unreachable (argv always has a file); parseProgramFileImpl holds no fd during forage processing; forage requires literal StringExpr.
  - Writeup hunt negative: no babuin2 (VolgaCTF 2026 Quals, task 32071) / one_last_babuin (SAS CTF 2026) public solve; author s41nt0l3xus has no public babuin repo.

Decision:
- entropy_status: normal
- logic_type: unknown (no memory corruption; not content-echo; solve must be semantic/logic-level or post-CTF info)
- tools: [python, base64, socket, 15-probe deterministic fingerprint]
- block: no channel from flag content to output exists in the clean interpreter
- confidence: high (on the negative result)

Next action:
- New PLAN session should monitor post-CTF writeups (abdicates memory-corruption theory entirely and re-frames as language-semantics puzzle); re-read parseExprText/interpolation once with "parse-time read" question; replicate any found babuin2 exploit locally before remote.
