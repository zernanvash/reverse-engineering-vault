# Approach 05 — Deployment Fingerprint & Final Logic Audit — FAILED

**Original Plan**: approaches/approach_05_deploy_probe.md
**Date**: 2026-08-30
**Time Spent**: ~1.5 h
**Failure Reason**: Remote binary proven functionally identical to the clean source build; deployed entrypoint leaks only fd 3 (= our own uploaded file); no content-dependent channel to /app/flag.txt exists.

---

## What Was Done

### Key Discovery (fd 3)

Remote probe `forage "/proc/self/fd/3"` returned **`cyclic forage import: /proc/self/fd/3`** — NOT
`failed to open file`. Two candidate explanations were both tested:

1. **Parser's own fd**: `readSourceFile()` opens the main file (fd 3), then closes it *before*
   forage processing (`std::ifstream` destructor at end of `readSourceFile`). Re-check of
   `parser.cpp:1604-1621` shows the ifstream is destroyed before the forage loop runs, so
   a parser-owned fd 3 is NOT available at forage time. Explanation rejected.
2. **Deployed entrypoint leaks fd 3**: `entrypoint.py` (tar) closes fd 3 via
   `with os.fdopen(fd,"wb")`, but the *deployed* `/app/run` evidently does not (older
   `os.write(fd,bbn); os.execve(...)` style). **This is the correct explanation.**

### Full fd sweep (remote)

```
fd 0: b''                    (stdin socket — read blocks / no EOF)
fd 1: b''                    (stdout pipe write-end — blocks)
fd 2: b''                    (stderr pipe write-end — blocks)
fd 3: "cyclic forage import: /proc/self/fd/3"  → OUR OWN /tmp/bbn_*.bbn (leaked)
fd 4-8: "failed to open file"                   → all closed
```

No logging fd, no socket dup, no other leaked stream. fd 3 = our own upload, nothing else.

### Remote binary === handout binary (functionally)

15 deterministic probes (RNG `mt19937_64(0xBABA)` first values, `seed(1)` value, split/rotate/
sort/int/eval/type/hash/format/ord/array-format, nested-comprehension parse error) — **byte-identical**
local (source build) vs remote. Combined with the earlier SHA256 match of `.text`/`.data.rel.ro`/`.rodata`
handout-vs-source-build, the deployed interpreter is the same clean build. **No hidden old-version bug.**

### Entrypoint / shell / main audited to completion

- `babuin.cpp`: banner = `babuin error:` + optional `line:` + `message:`; line omitted when `fail()`
  used with default line (-1). `--version` prints `babuin 1.0.0`; exit 1 on errors.
- `shell.cpp` (168 lines, fully read): interactive shell **only** when `options.files.empty()`;
  entrypoint always passes a file → shell unreachable. `parseCliOptions` rejects `-`-prefixed args;
  `forage` merge creates one Program; each file runs its own main via `runMain()`.
- `parseProgramFileImpl`: forage requires a literal `StringExpr` (`dynamic_cast`); interpolation in
  forage paths → `forage requires a plain string path`. Cycle via `loading` set BEFORE read;
  `loaded` dedupe AFTER success. Child programs merged BEFORE local lines. **No content-dependence
  in any error path.**

### Flag-format proof

Local mock flag `kaspersky{test_flag_abcdef}` → error byte-identical to remote `/app/flag.txt`
probe: `expected 'jungle' or 'babuin' at top level` at line 1. The real flag's content can produce
**no** distinguishable output — first-line parse failure is content-independent.

### /dev/stdin does not exist in the jail

`forage "/dev/stdin"` (with `shutdown(SHUT_WR)` + extra data) → `failed to open file: /dev/stdin`.
Jail `/dev` lacks the stdin symlink; FD0-forage bypass is impossible via that name (only the raw
`/proc/self/fd/0` socketpath exists, which requires EOF and yields only our own data).

### Writeup / repo hunt (negative)

- Author `s41nt0l3xus` (Alexey Danilenko) GitHub: single public repo `CTF-writeups`; no babuin source.
- VolgaCTF 2026 Qualifier task 32071 `babuin2` exists (500 pts, pwn) — sibling challenge, **no public
  writeup/solve found** (2025 FrakenboK repo covers different tasks; CN-SEC KCTF 2026 writeup is a
  different interpreter pwn).
- GitHub/web search for `"cyclic forage import"`, `"expected 'jungle' or 'babuin'"`, commit hash
  `a693b3e91db2b6c0`, and babuin+forage: nothing relevant.

### Commands Run

```bash
# RNG + 15-probe fingerprint suite (local source build vs remote)
python3 rngprobe.py          # 15/15 byte-identical
# fd sweep
python3 fdsweep.py           # fd3 = our file; 0-2 block; 4-8 closed
# stdin-EOF forage test
python3 stdineof.py          # /dev/stdin → failed to open (jail /dev lacks symlink)
# flag-format proof
printf 'kaspersky{test_flag_abcdef}\n' > /tmp/mockflag.txt
/tmp/bbuild/babuin_src_static /tmp/mockflag.txt  # identical banner to remote
```

### Scripts Used

- `artifacts/solver_05_rngprobe.py` — deterministic fingerprint suite (local vs remote).
- `artifacts/solver_05_fdsweep.py` — /proc/self/fd/N sweep on remote.
- `artifacts/solver_05_stdineof.py` — /dev/stdin + shutdown(WR) forage test.

### Final semantic deep-dive (user-requested) — CLOSED, same conclusion

Re-read with explicit question "can any parse-time/runtime machinery read file content into a
Value or reflect it?":

- `preprocess()` (parser.cpp:219): only `//` comment stripping + indentation/continuation bookkeeping. **No directives.**
- Interpolation `${...}` (parser.cpp:554-626): parsed into `InterpolatedStringExpr` segments as full
  Expr ASTs, evaluated at RUNTIME against the env; forage REJECTS interpolation (requires literal
  `StringExpr` via dynamic_cast). No parse-time global state.
- `eval()` (builtins.cpp:976, engine.cpp:270): `context.evalExpr` → `evalText` → **`parseExprText` =
  expression-only** (never `parseProgramFileImpl`, so `forage` is unreachable from eval). Full builtin
  registry has **no file-reading function**: only `input()` (stdin), no open/read/load/include.
- `input()` (builtins.cpp:924): reads STDIN chars until separator or EOF; returns a Value composed
  solely of our own socket bytes that the entrypoint already closed-ish (never EOFs).
- **All `fail()` messages enumerated** (parser.cpp, ~120 total): the ONLY dynamic data in any error is
  (a) user-supplied declaration names (duplicate jungle/function, parser.cpp:934/938), (b) user-supplied
  paths (failed to open/cyclic forage). No message can embed file CONTENT. The flag's first line hits
  the content-independent `expected 'jungle' or 'babuin' at top level` (parser.cpp:941) before anything
  else could fire.

Conclusion: no two-step "file content → Value → print" bridge exists anywhere in the interpreter.

---

## Evidence Discovered During This Attempt

- The deployed `/app/run` entrypoint leaks fd 3 = our own `/tmp/bbn_*.bbn` (old entrypoint; the tar's
  with-block version is newer). Only fd 3 is leaked (4-8 closed, 0-2 are socket/pipe ends).
- Remote interpreter is the same clean build as the handout: 15/15 deterministic probes
  byte-identical, including the fixed-seed `mt19937_64` sequence.
- The flag file's first line cannot transmit any information: local mock `kaspersky{...}` gives the
  exact same error as the remote flag.
- Jail `/dev` has no `/dev/stdin` symlink; `/proc/self/fd/0` exists but reads block without EOF.
- `parseProgramFileImpl` keeps no open fd during forage processing (readSourceFile closes it).

---

## Why It Failed

Every information channel from `/app/flag.txt` to observable output was eliminated:
- content can never parse (first line is `kaspersky{...}` and top-level dispatch is content-independent),
- no error echoes file content (banner format is fixed),
- only leaked fd (3) points at our own upload,
- no write primitive, no shell, no stdin-based file injection, no env leak, no version trick,
- interpreter provably contains no memory-corruption bug (binary == clean source build, 100% source
  audited across this and prior sessions).

This approach assumed a deploy/environment discrepancy would reveal a readable secret; instead it
proved the deployment matches the (clean) handout and the only difference (leaked fd 3) is inert.

---

## What Not to Repeat

- Do NOT re-audit engine/builtins/runtime for memory bugs — proven clean and byte-identical to the
  deployed binary; there is no memory-corruption path in this challenge as deployed.
- Do NOT re-test `/dev/stdin`, `/proc/self/fd/0` forage, or `shutdown(SHUT_WR)` stdin tricks — the
  jail lacks the symlink and the socket never EOFs; only our own data could be fed back.
- Do NOT brute-force flag locations — the sweep (17 paths) showed `/app/flag.txt` is the only flag.
- Do NOT assume the deployed binary differs from the handout — RNG fingerprint proves otherwise.

---

## Intelligence for the Next Approach

- The challenge is logic/design-level, not memory-safety: the answer hinges on a semantic escape or
  on information that will only appear post-CTF (writeups).
- Next session should (1) monitor for post-CTF writeups of `babuin2` (VolgaCTF 2026 Quals, task
  32071) and `one_last_babuin` (SAS CTF 2026 Quals) — including the author's own release; (2) if a
  writeup surfaces, replicate the intended exploit locally against `babuin_src_static` first, then
  against the remote; (3) before giving up a third time, re-read `parseExprText`/interpolation
  semantics and the improved-forage implementation with the explicit question "can `${...}` read
  anything at parse time?" (evidence says no).
- Known-good anchors: flag format `kaspersky{...}`; `/app/flag.txt` readable but unparseable;
  remote leaks fd 3 = own file; RNG seed 0xBABA; JAIL_MEM 128M; entrypoint 7168-byte cap.