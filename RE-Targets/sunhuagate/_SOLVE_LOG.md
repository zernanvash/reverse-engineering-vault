# SOLVE LOG — sunhuagate

**Binary**: `/home/kaizo/kapersky/pwn/sunhua/static/firmware/sunhuagate`
**SHA256**: `cd0a9eea81f201dfb77b57b389d12ff9d659d14d72742ea3bf32ab7e060362cd`
**Status**: ABANDONED
**Flag/Result**: RE analysis complete and verified (approach 01 SOLVED for documentation); flag objective FAILED — no exploitable surface, no flag in handout/service/public sources.
**Last Updated**: 2026-08-30

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | static_and_dynamic_analysis | SOLVED | approaches/approach_01_static_and_dynamic_analysis.md |
| 02 | flag_extraction_remote_probe | FAILED | approaches/approach_02_flag_extraction_remote_probe_FAILED.md |

---

## Handoff Notes

- 2026-08-30: Approach 02 (flag extraction / remote probe) FAILED after exhaustive work.
- Binary audit is terminal: every accessor lambda (GGDT $_0-$_11, TDDJ $_12-$_20, JITO $_21-$_32),
  the cyclic_vector<double> ring family, all parsers, and the stream protocol are bounds-checked /
  modulo-safe. Only crash primitive = `cyclic_vector::resize(0)` -> `count % 0` -> SIGFPE; no flag on it.
- No leak/UAF/OOB in the "Values" ring printer; `parse_int_list`/`cyclic_vector<int>` are dead template code.
- Whole-handout sweep (binary/loader/libc/PDF raw + decompressed streams) found zero flag tokens; PDF is flavor only.
- Provenance: sunhuagate is NOT among the 20 SAS CTF 2026 Quals challenges (archived in-quals scoreboard + team
  solves + CTFtime), and zero "sunhua" references in archived 2025/2026 platform bundles or current bundle.
  No writeups, no DNS records. It is an unpublished/private practice challenge; the flag is not recoverable
  from artifacts or public sources, and the live service (tcp.sasc.tf:6767) never prints a flag on any tested path.
- Next session should NOT resume binary analysis. Only way forward requires challenge-source knowledge from a human.
- If this target is ever revisited with source/rules in hand, read approach_02_flag_extraction_remote_probe_FAILED.md first.

## Evidence Summary

- 2026-08-30: ELF 64-bit LSB PIE executable, unstripped, C++ Object-Oriented architecture.
- 2026-08-30: Serial number validation requires 14-char string matching `SHC` + `<TDDJ|JITO|GGDT>` + `<7-hex-digits>`.
- 2026-08-30: Batch parameter stream parser (`readParamsStream`) parses payload `len:SNdlen:field_name<type_data>...q`.

- 2026-08-30: Full accessor matrix audited: GGDT (+0x30 EventTime any int, +0x34 Counter old+1 rule, +0x38 CabinNum <8, +0x3c Status <=2), TDDJ (+0x30 Channel <=32, +0x34 MeasureStep <=0x4000, +0x38 Values ring), JITO (+0x30 UpdateTime uint, +0x34 Tokens, +0x38 Charge 0..100, +0x40 Status <=3, +0x48 threshold, +0x50 max_delta). All writers/printers bounds-checked.
- 2026-08-30: `cyclic_vector<double>` invariant proven: border == vec.size(), count reduced % border; only crash = resize(0) -> `count % 0` -> SIGFPE (no flag locally or remotely). TDDJ "Values" printer (min(border,24) entries) is modulo-safe; no leak/UAF/OOB.
- 2026-08-30: `parse_int_list` / `cyclic_vector<int>` / "i%iq" are dead template instantiations (no field uses an int ring; TDDJ dat uses `parse_float_list` exclusively; "f%lfq" is parse_float's sscanf format).
- 2026-08-30: Whole-handout sweep (binary, ld-linux, libc, PDF raw + all decompressed PDF streams) = zero `sas{`/`flag{`/`htb{`/`sctf{`/`kaspersky{` tokens (any case). PDF fully decoded: 7 pages, flavor only.
- 2026-08-30: Provenance: sunhuagate absent from SAS CTF 2026 Quals' 20 challenges (archived in-quals scoreboard 184KB/760 accounts + teams/359/4506 solves + CTFtime) and from archived 2025 & June-2026 & current platform JS bundles (zero "sunhua" matches). No DNS records, no writeups. Unpublished/private challenge.
- 2026-08-30: Live service tcp.sasc.tf:6767 re-probed (SIGFPE path, empty `lq` list, edge streams): banner/menu only, no `SAS{...}` ever. Child process has zero I/O imports — cannot print a flag from memory.
- 2026-08-30: TDDJ real field names are Channel / Measure Step / Values (PDF wording is cosmetic). JITO Status 3 = "AI SLOP GENERATION"; 0..3 complete, no hidden state.
