---
target: sunhuagate
sha256: cd0a9eea81f201dfb77b57b389d12ff9d659d14d72742ea3bf32ab7e060362cd
format: ELF64
arch: x86-64
bits: 64
endian: little
entry: "00104790"
stripped: false
protections:
  pie: true
  nx: true
  canary: true
  relro: full
entropy_status: normal
logic_type: mixed
confidence: high
status: unsolved
flag: ""
---

## Analysis Log

### 2026-08-30 — Initial Triage & Ghidra Connection

Evidence:
- Target binary path: `/home/kaizo/kapersky/pwn/sunhua/static/firmware/sunhuagate`
- Binary is ELF64, unstripped, with C++ symbols (`SunhuaGate`, `isValidSN`, `GGDTDevice`, `TDDJDevice`, `JITODevice`, etc.).
- Ghidra MCP connected successfully to active project.

Decision:
- Perform static decompilation analysis of `main`, `mainLoop`, `isValidSN`, `readParamsStream`, `addDevice`, `editDeviceAggregation`, etc.
- Document binary mechanics and find serial number validation / flag / solve logic.

### 2026-08-30 — Final: Exhaustive Audit & Flag-Extraction FAILED

Evidence:
- Every accessor lambda (GGDT $_0-$_11, TDDJ $_12-$_20, JITO $_21-$_32), all parsers, and the
  `cyclic_vector<double>` ring family decompiled: all bounds-checked / modulo-safe. Only crash primitive
  is `resize(0)` -> `count % 0` -> SIGFPE; no flag on it (local + remote). Ring "Values" printer is a
  safe modulo read of attacker-written floats only; `parse_int_list`/`cyclic_vector<int>` are dead code.
- Whole-handout sweep incl. decompressed PDF streams: zero flag tokens. PDF fully decoded (CID fonts):
  7 pages of in-universe flavor (supplier 孙辉茶, menu [6] 数着陌生人的流). Child process has zero I/O imports.
- Provenance: sunhuagate is NOT among the 20 SAS CTF 2026 Quals challenges (archived in-quals scoreboard +
  team solves + CTFtime event 3109) and has zero references in archived 2025/June-2026/current platform
  bundles, DNS, Wayback, or public writeups. Unpublished/private practice challenge.
- Live service tcp.sasc.tf:6767 returns banner/menu/state only on all tested paths; never a flag.

Decision:
- entropy_status: normal
- logic_type: mixed (simulator/state-machine with bounds-checked fields)
- tools: Ghidra MCP, nm, Python/pwntools probes, pymupdf, fuzz/differential harnesses, Wayback CDX
- block: flag/exploitation
- confidence: high
- status: unsolved (flag not obtainable from artifacts or service; needs challenge-source knowledge)

Next action:
- STOP binary analysis. Recorded as ABANDONED in _SOLVE_LOG.md with approach_02_flag_extraction_remote_probe_FAILED.md.
- Only resume if a human provides challenge source/rules/flag-provisioning details.
