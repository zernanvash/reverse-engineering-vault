# SOLVE LOG — ohfrick

**Binary**: /home/kaizo/gaslight/rev/ohfrick/code.py (Python 3.12, obfuscated)
**SHA256**: 7bce000b719af91c5a4f23757a8a7e7c1b4591724f5d9dea482228f34cce448c
**Status**: SOLVED
**Flag**: `e50t3r1c_sn4k3` (leetspeak for "esoteric_snake")
**Last Updated**: 2026-08-17

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | pythonfuck_layered_decode | SOLVED | approaches/approach_01_pythonfuck_layered_decode.md |

---

## Handoff Notes

> Read this before starting any new session.

- Target is a single 62,811-byte line of PythonFuck-style obfuscation:
  `eval(A)(B)` where every string is built from `str(...)`/`str(eval)[i]`/
  `str(str)[i]`/`True`/`False` indexing and nested `eval` calls.
- Full static decode succeeded with a repr-faithful eval shim
  (`__repr__` = "<built-in function eval>") + restricted `__builtins__`
  (see artifacts/deobfuscate_v2.py). v1 failed because binding eval to a
  Python function changed `str(eval)`.
- Final payload (captured, never executed): a 14-char input validator
  (see artifacts/layers/payload_000_exec.txt) that prints "o" + f[-2].
- Constraints admit 4 valid inputs; only `e50t3r1c_sn4k3` reads as a word
  ("esoteric_snake"). All 4 verified against the original binary (rc=0, "ok").
- DO NOT re-run v1 decoder; it is wrong by design (repr corruption).
- `credits` builtin exists in script mode; str(credits).strip()[4:6] == 'ks'.

---

## Evidence Summary

- 2026-08-17: File is a single expression statement; AST contains only
  List/Compare/Eq/BinOp(Add)/Name/Call/Subscript/Tuple nodes; names used in
  layer 1 are only `eval` (848x) and `str` (2392x).
- 2026-08-17: Top-level structure is `eval(A)(B)`; A (748 B) builds the
  callable (word "float" etc. decoded from `str(eval)`/`str(str)` reprs);
  B (62,055 B) is the payload-driving argument.
- 2026-08-17: 527 recursive eval calls, max depth 1 (chain is iterative
  string rewriting), single payload captured at the end via "exec" shim.
- 2026-08-17: Payload: `f,i,o=input("f:"),int,ord; assert len(f)==14; T=[...]`;
  F=[...]; assert all(T); assert not any(F); print("o"+f[-2]).
- 2026-08-17: Constraint derivations: f[0]='e' (str(True)[-1]); f[1:3]="50"
  (5**2*2==50); f[3]='t', f[5]='r', f[9]='s' ("reset"); f[7]='c'
  (ord+2 check); f[8]='_'; f[12]='k', f[13]='3' (credits slice 'ks' -> f[9]='s').
  F4 forces f[6]='1' and f[10]='n' (str(None)[::-1][:2]=='en').
  F1/F3: i(f[4])+1 == i(f[11]), f[11] even. => f[4] in {1,3,5,7}, f[11]=str(f[4]+1).
- 2026-08-17: 4 valid inputs: e50t{1|3|5|7}r1c_sn{2|4|6|8}k3. All pass the
  original binary (rc=0, output "ok"). Only f[4]='3' yields "esoteric_snake"
  (e-5-0-t-3-r-1-c = e-s-o-t-e-r-i-c, s-n-4-k-3 = s-n-a-k-e).
- 2026-08-17: Decoder layer log confirms strictly sequential chain: first
  layers are 16, float, [].clear, 13, chr, 120, exec (all 526 layers at
  depth 1). WRITEUP.md added with full tools-and-methods walkthrough.
