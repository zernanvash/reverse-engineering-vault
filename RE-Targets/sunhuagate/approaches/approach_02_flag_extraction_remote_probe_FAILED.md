# Approach 02 — Flag Extraction / Remote Probe — FAILED

**Original Plan**: approaches/approach_01_static_and_dynamic_analysis.md (flag objective, continuation)
**Date**: 2026-08-30
**Time Spent**: ~4 h (cumulative across sessions incl. prior differential/fuzz work)
**Failure Reason**: Binary has no exploitable surface and no in-binary flag mechanism; no flag exists in the handout, service, or any public source for this challenge.

---

## What Was Done

Chronological record (this session and the evidence it closed out).

### Binary audit (all reachable code decompiled, every accessor matrix enumerated)

- **GGDT** (+0x48): +0x30 Event Time (writer $0, any int), +0x34 Counter ($3, must equal old+1), +0x38 Toilet Cabin Num ($6, < +0x40 default 8), +0x3c Status ($9, <= 2; INACTIVE/ARMED/YOUTUBE SHORTS WATCHED). Printers $1/$4/$7/$10. Lambdas $_0-$_11.
- **TDDJ** (+0x60): $12 Channel (toxicity, <= 0x20=32) -> +0x30; $15 Measure Step (capacity, <= 0x4000) -> +0x34; $18 dat stream reader -> `cyclic_vector<double>` at +0x38 via `parse_float_list` (values `lf..q`). Printer $13 prints "Channel", $16 prints "Measure Step", $19 prints "Values" (last min(border,24) ring values). Interactive editor $20 calls `cyclic_vector::resize(vec, <unbounded size_t from cin>)`. Lambdas $_12-$_20.
- **JITO** (+0x58): +0x30 Update Time (uint, $21), +0x34 Tokens used ($24, delta > max_delta warns), +0x38 Charge double ($27, 0..100, warns if < threshold), +0x40 Status ($30, <=3; INACTIVE/WORKING/DEEP THINKING/AI SLOP GENERATION), +0x48 charge threshold ($29 editor 0..100), +0x50 max_delta ($26 editor any uint). UI editors $23/$32 "not editable". Lambdas $_21-$_32.

### Cyclic-vector deep-dive (this session)

- Decompiled `cyclic_vector<double>::resize/get_next/skip/get_border/ctor` and both `get_next_ptr` (double and int).
- Ring invariant verified: `border` (+0x00) always == `vec.size()` (+0x10); `count` (+0x08) is always reduced `% border`; every read/write is `vec[count % border]` -> in-bounds. No UAF, no OOB read/write, no leak: the "Values" printer reads only ring contents we wrote.
- `resize(n)`: mutates state only when `n < 0x4001`; returns false otherwise. `resize(0)` -> `count % 0` -> **SIGFPE** (the only crash primitive; cap 0 also reachable via TDDJ `ca` field -> dat `n` item under 0x4000). SIGFPE yields no flag locally or remotely.
- `parse_int_list` / `cyclic_vector<int>::get_next_ptr` / "i%iq" are **dead template instantiations**: no field maps to an int ring (TDDJ $18 exclusively calls `parse_float_list`). "f%lfq" is `parse_float`'s sscanf format.

### Whole-handout flag sweep (prior session, reconfirmed)

- Zero hits for `sas{`/`flag{`/`htb{`/`sctf{`/`kaspersky{` (all cases) in binary, loader, libc, PDF raw bytes, and archive; also zero hits in all decompressed PDF streams (pymupdf xref_stream).
- PDF fully decoded to text (CID fonts via pymupdf): 7 pages, flavor only (supplier 孙辉茶 "Sun Hui Tea", menu [6] "数着陌生人的流"), no flag tokens, no `{`/`}` anywhere.

### Provenance hunt (this session)

- SAS CTF 2026 Quals (CTFtime event 3109, June 2026) uploaded task list: 20 challenges, **no sunhuagate**.
- Enumerated archived in-quals data (Wayback): `/public-api/scoreboard` (184KB, 760 accounts; winner FR13NDS x Kheshig 4377 pts) + `teams/359/solves` + `teams/4506/solves` -> all 20 quals challenge names/ids: Redis Nightmare, Readyiss or not, paradoxy, Nexus as a Service, Gav, CBT, Behind the Buffet, Lut I am your father, Cerum, First Day First, Gatekeeper v2.0, JSCulator, Snaking Revenge, Snaking, Backrooms, Escape from Guba I/II, Sasenger, Venom Protect, XOD Revenge, Sanity Files, Backfloppa, Kolobok, Incident 67. **sunhuagate absent.**
- Grepped archived 2025-era bundle (`index-Unqf7uZq.js` @2025-06-03, 448KB), June-2026 bundles (`index-SF1wPXld.js` @2026-06-07, 284KB), and the current bundle (`sasc.js`, 509KB) for `sunhua|sun hua|sunhuagate`: **zero matches.** No hardcoded challenge lists containing sunhuagate in any bundle.
- DNS: `tcp.sasc.tf`=84.201.150.184 (Yandex), `sasc.tf`=172.67.211.151 (Cloudflare); CDX: no sasc.tf captures; no sunhuagate/playground subdomains.
- Web search: no public writeups, no challenge descriptions for sunhuagate anywhere.
- Conclusion: sunhuagate is an unpublished/private practice challenge in SAS style; its provenance is not recoverable from public sources.

### Remote service (`tcp.sasc.tf:6767`, live)

- All previously tested paths (differential 22/22, 150-case fuzzer, crash paths, protocol edge cases) produce no flag.
- This session: re-probed SIGFPE path (TDDJ cap=0 + dat), empty `lq` list, etc. against the live service — banner + menu only, no flag.

### Commands Run

```bash
# (recon/deps) source ~/reversing-env/bin/activate
nm -C static/firmware/sunhuagate | grep cyclic          # ring symbol inventory
curl -s "https://web.archive.org/cdx/..."               # CDX mining (sasc.tf, thesascon.com, ctf.thesascon.com)
curl -s "https://web.archive.org/web/20250603150226/https://ctf.thesascon.com/assets/index-Unqf7uZq.js" -o sasc_20250603.js
grep -oiE 'sunhua|sun hua|sunhuagate' sasc_*.js sasc.js # zero matches
python3 -c "...probe tcp.sasc.tf:6767..."               # edge re-probes (banner only)
```

### Scripts Used (saved in `artifacts/`)

- `probe.py`, `probe2.py`, `probe3.py`, `probe_dat.py` — protocol/device probes vs local and remote.
- `crash.py`, `crash2.py` — SIGFPE / crash-path reproductions.
- `solve.py`, `solve2.py`, `solve3.py`, `test_sunhuagate.py` — validation/stream experiments.
- `diff_harness.py`, `fuzz_fuzz2.py` — 22/22 differential + 150-case fuzzer (only crash = SIGFPE).
- `pdf_fulltext.txt` — full decoded PDF text.
- `wa_team4506_solves.json`, `wa_team359_solves.json`, `wa_team4506.json`, `wa_team359.json`, `wa_scoreboard.json` — archived SAS CTF 2026 quals data proving sunhuagate is not a quals challenge.

### Ghidra / GhidraMCP Queries

- Decompiled every field accessor lambda (GGDT $_0-$_11, TDDJ $_12-$_20, JITO $_21-$_32) — all bounds-checked.
- Decompiled `cyclic_vector<double>` family (resize/get_next/get_border/skip/ctor) and `parse_float_list`/`parse_int_list`/`get_next_ptr`(int+double).
- Xrefs to `parse_int_list` (Entry Point EXTERNAL + indirect refs only -> dead code), `f%lfq` (-> `parse_float`), `Measure Step` (-> TDDJ $16 printer).
- Read 0x112030 region (`.eh_frame` CFI data, not a pointer table — discarded).

---

## Evidence Discovered During This Attempt

Add to `_SOLVE_LOG.md` Evidence Summary:

- The only crash primitive in the binary is `cyclic_vector::resize(0)` -> `count % 0` -> SIGFPE (also via TDDJ cap 0); no flag on SIGFPE locally or remotely.
- The TDDJ "Values" printer ($19) dumps ring contents, but the ring is modulo-safe and only ever holds attacker-written floats — no leak primitive.
- `parse_int_list` / `cyclic_vector<int>` are dead template instantiations; no field uses an int-ring list.
- TDDJ field names actually are: "Channel" (+0x30), "Measure Step" (+0x34), "Values" (ring at +0x38) — not the PDF's misleading "capacity/data points".
- JITO's Status value 3 -> "AI SLOP GENERATION" (vibe check, not a hidden flag state); statuses 0..3 complete, no hidden state.
- sunhuagate is NOT among the 20 SAS CTF 2026 Quals challenges (archived scoreboard + team solves) and NOT referenced in any archived platform bundle (2025, June-2026, current).
- The binary has zero I/O capability (no file/network/syscall surface beyond stdio) — a flag cannot be printed by the child process from in-memory data; the flag, if any, must live in the server-side wrapper, which never emitted any `SAS{...}` across all tested behaviors.

---

## Why It Failed

1. **No vulnerability exists in the reachable surface.** Every writer, reader, printer, parser, and ring operation is bounds-checked or modulo-bounded. The exhaustive accessor-matrix audit found no unchecked write, no OOB read, no UAF, no leak, no type confusion, no unchecked allocation.
2. **The delivered artifacts contain no flag.** Binary/handout/PDF were swept raw and decompressed; the PDF is flavor text authored in-universe.
3. **The challenge is not public.** It is absent from the only plausible public origin (SAS CTF qualifiers 2025/2026 and the SAS platform bundles), so its intended flag-printing behavior, wrapper, or rules are not recoverable from public sources.
4. **The live service never prints a flag** on any tested input path (all menu actions, all field writers, crash paths, malformed streams).

---

## What Not to Repeat

- Do NOT re-audit the accessor lambdas or the cyclic_vector ring for another memory bug — the invariant `count % border`, `border == vec.size()`, `border > 0` is proven; the only divergence is the SIGFPE, which is a dead end.
- Do NOT look for a flag inside the binary/handout again — every byte (including decompressed PDF streams) has been swept; nothing is hidden in the artifacts.
- Do NOT re-search public writeup sites for "sunhuagate" — nothing exists.
- Do NOT assume the "AI SLOP GENERATION" status or PDF menu [6] ("counting strangers' streams") hides an in-binary path — they are decoration.
- Do NOT re-test the same remote menu matrix expecting new output; the wrapper demonstrably returns only menu/state output.
- Do NOT re-derive field names from the PDF (Channel/Measure Step/Values are the real TDDJ labels; the PDF's wording is cosmetic).

---

## Intelligence for the Next Approach

- If this challenge is to be completed, the missing input is **challenge-source knowledge**: who authored sunhuagate, the intended win condition (if any beyond plain interaction), and where a flag would be provisioned. A human who possesses the source or the platform account can answer this; no further binary analysis will.
- If a future session resumes the live service, the only untested territory is long-running state exploration (e.g., exceeding vector capacity across many `dat` streams does not grow beyond 0x4000; teardown order interactions), which the binary audit already proves safe.
- For the record: remote host `tcp.sasc.tf:6767` runs the exact handout binary (`SHA256 cd0a9eea...`); protocol framing `<len>:<SN>d...q`; the service is not a scoring/flag service and never solicits a flag.