# Writeup — ohfrick (code.py)

| Field | Value |
|---|---|
| Challenge folder | `/home/kaizo/gaslight/rev/ohfrick/` |
| Target | `code.py` — 1 line, 62,811 bytes |
| SHA-256 | `7bce000b719af91c5a4f23757a8a7e7c1b4591724f5d9dea482228f34cce448c` |
| Language | Python 3 (CPython 3.12.3, little-endian host) |
| Obfuscation | PythonFuck-style expression obfuscation |
| Flag | `e50t3r1c_sn4k3` |
| Artifacts | `artifacts/deobfuscate_v2.py`, `artifacts/solve.py`, `artifacts/layers/` |

---

## 1. Challenge Overview

`code.py` is a single enormous line of Python. Every token is built at runtime
from strings like `str(True)`, `str(eval)`, and character indexing, then
re-evaluated in nested `eval()` calls. The script is not packed or encrypted —
it is *procedurally generated source*: a long chain of string rewrites that
eventually yields a normal Python program. Solving it means decoding that
chain, then solving the decoded program's input constraints.

The decoded program is a 14-character input validator. It accepts four
different inputs; only one of them reads as a word, which is the flag.

---

## 2. Initial Triage

```bash
$ wc -c /home/kaizo/gaslight/rev/ohfrick/code.py
62811 /home/kaizo/gaslight/rev/ohfrick/code.py

$ sha256sum /home/kaizo/gaslight/rev/ohfrick/code.py
7bce000b719af91c5a4f23757a8a7e7c1b4591724f5d9dea482228f34cce448c

$ file code.py
Python script, ASCII text, with very long lines
```

The first inspection tool is the Python **`ast`** module — it parses the
syntax tree *without executing anything*:

```bash
$ python3 - <<'EOF'
import ast, pathlib, collections
src = pathlib.Path("code.py").read_text()
t = ast.parse(src)
print(collections.Counter(type(n).__name__ for n in ast.walk(t)))
print(collections.Counter(n.id for n in ast.walk(t) if isinstance(n, ast.Name)))
print(ast.dump(t.body[0].value, include_attributes=False, annotate_fields=False)[:400])
EOF

Counter({'Load': 15092, 'List': 9861, 'Compare': 5150, 'Eq': 5150,
         'BinOp': 4541, 'Add': 4541, 'Name': 3240, 'Call': 2749,
         'Subscript': 1366, 'Tuple': 625, 'Module': 1, 'Expr': 1})
Counter({'eval': 848, 'str': 2392})
Call(Call(Name('eval', Load()), [BinOp(...)]), [BinOp(...)])
```

Three facts fall out immediately:

1. The AST contains **no literals** — no strings, no numbers, no `if`
   statements. Only comparisons, addition, `str()`/`eval()` calls, lists,
   tuples, and indexing.
2. Only two identifiers exist in layer 1: **`eval` (848 uses) and
   `str` (2392 uses)**. This is the PythonFuck family: everything else is
   derived from `str(...)` of builtins and booleans.
3. The top-level shape is `eval(A)(B)` — an outer `eval` whose result is
   *called* with another argument.

---

## 3. PythonFuck Primer

Before decoding, translate the vocabulary by hand:

| Obfuscated | Meaning |
|---|---|
| `[] == []` | `True` |
| `() == []` | `False` |
| `True + True` | `2` (bool arithmetic) |
| `str(True)` | `'True'` |
| `str(False)` | `'False'` |
| `str(str)` | `"<class 'str'>"` |
| `str(eval)` | `"<built-in function eval>"` |

So the fragment:

```python
str([] == [])[([] == []) + ([] == []) + ([] == [])]
```

is just:

```python
"True"[3]  ==  'e'
```

A slightly longer fragment builds a real word:

```python
str(eval)[10]                                   # "<built-in function eval>"[10] -> 'f'
+ str(str)[2]                                   # "<class 'str'>"[2]              -> 'l'
+ str(eval)[eval(str(False+True) + str(True*6))]# eval("1"+"6") = 16 -> [16]       -> 'o'
+ str(() == [])[[] == []]                       # "False"[1]                       -> 'a'
+ str(eval)[5]                                  # [5]                              -> 't'
# == "float"
```

Then `eval("float")` returns the `float` type and `float()` is `0.0` — the
chain can fabricate arbitrary builtins from their reprs. The same trick
builds `chr`, `ord`, `len`, `eval`, and finally `exec`.

---

## 4. The Outer Structure

`ast.get_source_segment()` isolates the two halves of the top-level call:

```
eval(A)(B)
   │   └─ B: 62,055 chars  → the payload-driving argument
   └─ A:    748 chars      → constructs the callable (word-building)
```

A contains only six nested `eval(...)` sub-expressions; three of them reduce
to the plain strings `'16'`, `'13'`, and `'120'` (index and call arguments).
The whole chain is **iterative string rewriting**: each `eval` of a layer
string yields the next layer string, until the last one builds the string
`"exec"` and passes the final program to it. The decoder's log shows this
directly — the first layers evaluated are `16`, `float`, `[].clear`, `13`,
`chr`, `120`, `exec`, ... (all 526 layers at depth 1, strictly sequential;
`eval("[].clear")` and `chr(120)` are the classic PythonFuck tricks for
fabricating method objects and the letter `'x'`).

---

## 5. Manual Decoding — the Important Pitfall

The natural reflex is to run the file with `eval` replaced by a Python
function that returns its argument (so nothing executes). **That silently
corrupts the decode**, because the obfuscation indexes into `str(eval)`:

```python
str(eval)        # "<built-in function eval>"        (real builtin)
str(fake_eval)   # "<function fake_eval at 0x7f8...>" (normal function)
```

Every character taken from that repr shifts, and the reconstructed words
become garbage (during development a word came out as `'hltad'` instead of
`float`). The fix is a callable **shim whose `__repr__` is byte-identical to
the real builtin's repr**:

```python
class EvalShim:
    def __repr__(self):
        return "<built-in function eval>"
    def __call__(self, src, *args, **kwargs):
        return decoder.seval(src)   # controlled evaluation
```

Because `str(shim)` is exactly `"<built-in function eval>"`, all character
indices keep their real values, while every nested `eval` stays under the
decoder's control.

---

## 6. Tool-Assisted Decoding (the working decoder)

Full script: `RE-Targets/ohfrick/artifacts/deobfuscate_v2.py`

Design (three layers of defense):

1. **Namespace** — every layer string is evaluated with real Python
   semantics (real `str`, real arithmetic, real slicing, real lambdas) in one
   controlled globals dict:

   ```python
   GLOBALS = {
       "eval": EvalShim(self),      # repr == "<built-in function eval>"
       "exec": ExecShim(self),      # repr == "<built-in function exec>"
       "str":  str,
       "__builtins__": SAFE_BUILTINS,  # no open/print/input/__import__/...
   }
   ```

2. **Restricted builtins** — only side-effect-free names are allowed
   (`chr`, `ord`, `len`, `int`, `float`, `type`, ...). Anything that needs
   `open`, `print`, `input`, `__import__`, `exec`, or `eval` fails with a
   `NameError` and is treated as a *payload string*, never executed.

3. **Exec shim** — instead of running the final program, `ExecShim.__call__`
   records the code string and returns `None` (mirroring real `exec`):

   ```python
   class ExecShim:
       def __repr__(self): return "<built-in function exec>"
       def __call__(self, src, *args, **kwargs):
           decoder.payloads.append(("exec", src))
           return None
   ```

Run it:

```bash
$ python3 artifacts/deobfuscate_v2.py
top-level result: None
eval calls: 527 | max depth: 1
layers logged: 526 | payloads: 1
=== FINAL PAYLOAD(S) ===
--- [exec] ---
f,i,o=input("f:"),int,ord
...
```

**527 eval calls, 1 payload.** All 526 intermediate layer strings were saved
to `artifacts/layers/layer_*.txt` for audit; the captured program is
`artifacts/layers/payload_000_exec.txt`.

Safety note: this approach never executes the payload. If you prefer to run
the original script, do it in a disposable VM/Docker container, ideally under
`strace -f -e trace=file,process,network` to observe what it accesses, and
pipe the candidate input via stdin.

---

## 7. The Recovered Payload

```python
f,i,o=input("f:"),int,ord
assert len(f)==14
T=[f[8]=="_",5**2*2==i(f[1:3]),f[0]==str(True)[-1],
   "reset"==f[5]+f[0]+f[9]+f[0]+f[3],
   f[12]+f[i(f[-1])**2]==str(credits).strip()[4:6]]
F=[i(f[4])+i(f[6])!=i(f[11]),o(f[7])+2!=o(f[0]),i(f[11])%2,
   str(None)[::-i(f[6])][:2]!=f[0]+f[10],
   i(f[6])**i(f[i(f[6])])>i(f[-1])]
assert all(T)
assert not any(F)
print("o"+f[-2])
```

A normal constraint checker: `T` must be all true, `F` must be all false.
`f` is the 14-character input. The script prints `"o" + f[-2]`.

---

## 8. Solving the Constraints

All derivations below were verified by running the payload (and the original
binary) with the resulting candidates.

### Fixed positions (from `T`)

| Expression | Force | Reason |
|---|---|---|
| `f[8] == "_"` | `f[8] = '_'` | direct |
| `5**2*2 == i(f[1:3])` | `f[1:3] = "50"` | `5**2*2 = 50` |
| `f[0] == str(True)[-1]` | `f[0] = 'e'` | `"True"[-1] = 'e'` |
| `"reset" == f[5]+f[0]+f[9]+f[0]+f[3]` | `f[5]='r'`, `f[9]='s'`, `f[3]='t'` | letter-by-letter |
| `f[12]+f[i(f[-1])**2] == str(credits).strip()[4:6]` | `f[12]='k'`, `f[13]='3'` | see below |

For the last one:

```bash
$ python3 -c "print(repr(str(credits).strip()[4:6]))"
'ks'
```

`i(f[-1])**2` must be a valid index `< 14`, so `f[13] ∈ {0,1,2,3}`; the only
option that makes `f[12] + f[idx]` equal `'ks'` is `idx = 9`:
`f[12]='k'`, `f[9]='s'`, hence `f[13]='3'`.

### Fixed positions (from `F`, which must all be false)

| Expression (must be False) | Force |
|---|---|
| `o(f[7]) + 2 != o(f[0])` | `o(f[7]) = 101-2 = 99` → `f[7] = 'c'` |
| `str(None)[::-i(f[6])][:2] != f[0]+f[10]` | `'None'[::-1][:2] == 'en'` → `f[6]='1'`, `f[10]='n'` |
| `i(f[6])**i(f[i(f[6])]) > i(f[-1])` | `1**i(f[1]) = 1 > 3`? False → consistent |

The `str(None)` slice is the discriminator: `'None'[::-1][:2]` is `'en'`,
`'None'[::-2][:2]` is `'eo'` (never `'e'+x`), so only `f[6]='1'` works.

### Remaining digits

| Expression | Force |
|---|---|
| `i(f[4]) + i(f[6]) != i(f[11])` (must be False) | `i(f[4]) + 1 == i(f[11])` |
| `i(f[11]) % 2` (must be falsy) | `i(f[11])` even |

So `f[4] ∈ {1,3,5,7}` and `f[11] = str(i(f[4])+1)`. Full skeleton:

```
e 5 0 t ? r 1 c _ s n ? k 3
```

### Four accepted inputs

| `f[4]` | `f[11]` | Candidate | Reads as |
|---|---|---|---|
| 1 | 2 | `e50t1r1c_sn2k3` | "esot**i**ric_sn**a**ke" ✗ |
| 3 | 4 | `e50t3r1c_sn4k3` | **"esoteric_snake"** ✓ |
| 5 | 6 | `e50t5r1c_sn6k3` | "esot**s**ric" ✗ |
| 7 | 8 | `e50t7r1c_sn8k3` | "esot7ric" — not a word ✗ |

All four pass every constraint; the challenge's weak checks accept all of
them. But only `e50t3r1c_sn4k3` decodes as leetspeak:
`e-5-0-t-3-r-1-c` → `e-s-o-t-e-r-i-c`, `s-n-4-k-3` → `s-n-a-k-e`.

**Flag: `e50t3r1c_sn4k3`**

---

## 9. Verification Against the Original Binary

The obfuscated script itself was run (it is benign: reads stdin, asserts,
prints one line) with the candidate piped in:

```bash
$ printf 'e50t3r1c_sn4k3\n' | python3 /home/kaizo/gaslight/rev/ohfrick/code.py
f:ok
$ echo $?
0
```

Exit code `0`, output `ok` (`"o" + f[-2]` = `'o' + 'k'`). The other three
candidates also pass (constraints are intentionally loose) — the leetspeak
reading is the intended flag.

---

## 10. Tools That Work (and Why)

| Tool | Use here |
|---|---|
| Python `ast` | Parse without executing; enumerate node/name counts; `ast.get_source_segment()` to split `eval(A)(B)` into A and B |
| Python `ast.dump()` | Read the exact tree shape when the line is unreadable |
| Python `tokenize` | Fallback when a file is one giant line and `ast` errors |
| Custom evaluator (shim) | The only faithful decode: real semantics + repr-exact `eval` shim + restricted builtins |
| `python3 -c "..."` | Probe builtin reprs (`str(credits).strip()[4:6]`, `str(None)[::-1][:2]`) and validate candidate words |
| `subprocess` + original binary | Final verification of candidate inputs (rc, stdout) |
| `strace -f -e trace=file,process,network` | Observe runtime behavior before trusting a decoded payload |
| Docker / disposable VM | Isolated execution environment for untrusted payloads |

**Tools that do not help here**: CyberChef-style encoders are for decoding
data blobs, not for interpreting Python expression semantics; `pycdc` /
`uncompyle6` decompile *bytecode* (`.pyc`), but the challenge ships plain
source; angr/Ghidra are for native binaries. The entire problem is Python
semantics, so the right tool is a controlled Python evaluator.

---

## 11. Artifacts

```
RE-Targets/ohfrick/
├── _SOLVE_LOG.md                          # status SOLVED, flag, evidence
├── _TARGET_NOTE.md                        # YAML frontmatter + analysis log
├── WRITEUP.md                             # this file
├── approaches/
│   └── approach_01_pythonfuck_layered_decode.md
└── artifacts/
    ├── deobfuscate.py                     # v1 — intentionally broken (repr bug), kept as record
    ├── deobfuscate_v2.py                  # working decoder (EvalShim/ExecShim)
    ├── solve.py                           # constraint solver
    ├── flag.txt                           # e50t3r1c_sn4k3
    └── layers/
        ├── layer_0000_*.txt ...           # 526 decoded layer strings
        └── payload_000_exec.txt           # the recovered 14-char validator
```

---

## 12. Flag

```
e50t3r1c_sn4k3
```
