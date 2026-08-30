# Approach 01 — PythonFuck Layered Decode

**Slug**: pythonfuck_layered_decode
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 60 min
**Tier**: 2 (static analysis)
**Tools**: Python 3.12 ast, custom layered evaluator, subprocess verification

---

## Evidence Basis

- Source: `file` + AST census of code.py — single expression statement;
  nodes only List/Compare/Eq/BinOp(Add)/Name/Call/Subscript/Tuple; names in
  layer 1 are only `eval` (848x) and `str` (2392x) -> PythonFuck family.
- Source: top-level AST is `eval(A)(B)` (Call whose func is Call(eval, [A]));
  A is 748 chars, B is 62,055 chars.

---

## Strategy

Execute the obfuscation chain with REAL Python semantics but a restricted
namespace, using a callable whose `__repr__` is exactly
"<built-in function eval>" so `str(eval)`-based word building stays
byte-identical to the real program. Any layer string that leaves the
restricted surface (NameError/SyntaxError) is treated as the final payload:
captured for inspection, never executed. Then solve the payload's constraints.

---

## Steps

1. v1 attempt: bind eval -> Python function. FAILED: `str(eval)` became
   "<function seval at 0x...>", corrupting decoded words ("hltad").
2. v2: EvalShim/ExecShim with exact builtin reprs + restricted
   `__builtins__` (no open/print/input/__import__/exec/eval/compile).
3. Decode chain: 527 eval calls, 1 payload captured via exec shim.
4. Solve payload constraints analytically; enumerate 4 valid inputs.
5. Verify all 4 inputs against the ORIGINAL binary (subprocess, rc=0, "ok").

## Expected Output (achieved)

Decoded program:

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

Valid inputs (all verified against the binary): `e50t1r1c_sn2k3`,
`e50t3r1c_sn4k3`, `e50t5r1c_sn6k3`, `e50t7r1c_sn8k3`.
Flag: **`e50t3r1c_sn4k3`** (leetspeak "esoteric_snake").

---

## Abort Criteria (not triggered)

- If a layer string required I/O builtins to decode correctly -> would have
  switched to sandboxed subprocess execution.
- If the payload had used side-effecting escapes -> captured string instead.
