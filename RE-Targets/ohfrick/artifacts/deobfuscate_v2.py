#!/usr/bin/env python3
"""
deobfuscate_v2.py — Fidelity-correct layered decoder for PythonFuck code.

Target: /home/kaizo/gaslight/rev/ohfrick/code.py
SHA256: 7bce000b719af91c5a4f23757a8a7e7c1b4591724f5d9dea482228f34cce448c

Why v2
------
v1 bound `eval` to a plain Python function, so `str(eval)` rendered as
"<function seval at 0x...>" instead of "<built-in function eval>", corrupting
every word the obfuscation builds from that repr. Fidelity requires
str(eval) == "<built-in function eval>" exactly.

Mechanism
---------
A callable shim whose __repr__ returns exactly "<built-in function eval>"
(and an exec shim returning "<built-in function exec>") is installed as
`eval`/`exec` in a restricted globals namespace together with the REAL `str`:

    GLOBALS = {
        "eval": <repr-faithful shim -> decoder.seval>,
        "exec": <repr-faithful shim -> decoder.sexec>,   # captures, never runs
        "str":  <real builtin str>,
        "__builtins__": <safe allowlist dict>,           # no I/O names
    }

Every layer string is parsed (ast) and evaluated (real Python semantics) in
this namespace, so all arithmetic, indexing, calls, lambdas, and builtin
lookups behave EXACTLY as in the real program. Layers that cannot be evaluated
in the restricted surface (NameError/SyntaxError) are treated as the FINAL
PAYLOAD: the source string is captured for inspection and returned to the
caller without executing its side effects.

All layers and payloads are logged to artifacts/layers/.
"""
import ast
import pathlib
import sys

SRC_PATH = pathlib.Path("/home/kaizo/gaslight/rev/ohfrick/code.py")
OUT_DIR = pathlib.Path(
    "/home/kaizo/reverse-engineering-vault/RE-Targets/ohfrick/artifacts/layers")

SAFE_BUILTINS = {
    "str": str, "chr": chr, "ord": ord, "len": len, "bool": bool,
    "int": int, "float": float, "list": list, "tuple": tuple, "dict": dict,
    "set": set, "frozenset": frozenset, "bytes": bytes, "bytearray": bytearray,
    "range": range, "complex": complex, "object": object, "type": type,
    "slice": slice, "property": property, "staticmethod": staticmethod,
    "classmethod": classmethod, "super": super,
    "repr": repr, "format": format, "abs": abs, "min": min, "max": max,
    "sum": sum, "sorted": sorted, "reversed": reversed, "zip": zip,
    "map": map, "filter": filter, "enumerate": enumerate, "any": any,
    "all": all, "isinstance": isinstance, "issubclass": issubclass,
    "hasattr": hasattr, "getattr": getattr, "setattr": setattr,
    "delattr": delattr, "hex": hex, "oct": oct, "bin": bin,
    "divmod": divmod, "pow": pow, "round": round, "iter": iter, "next": next,
    "hash": hash, "id": id, "callable": callable, "ascii": ascii,
}
# Deliberately ABSENT: eval, exec, compile, open, input, print, __import__,
# globals, locals, vars, dir, help, breakpoint, exit, quit, __builtins__.

MAX_CALLS = 50000
MAX_DEPTH = 300


class EvalShim:
    """Callable whose repr matches the real builtin eval exactly."""

    def __init__(self, decoder):
        self._decoder = decoder

    def __repr__(self):
        return "<built-in function eval>"

    def __call__(self, src, *args, **kwargs):
        return self._decoder.seval(src)


class ExecShim:
    """Callable whose repr matches the real builtin exec exactly.
    Captures the code string as a payload instead of executing it."""

    def __init__(self, decoder):
        self._decoder = decoder

    def __repr__(self):
        return "<built-in function exec>"

    def __call__(self, src, *args, **kwargs):
        return self._decoder.sexec(src)


class PythonFuckDecoder:
    def __init__(self):
        self.calls = 0
        self.depth = 0
        self.layers = []     # (depth, kind, result_repr, src)
        self.payloads = []   # (kind, src)
        self.globals = {
            "eval": EvalShim(self),
            "exec": ExecShim(self),
            "str": str,
            "__builtins__": dict(SAFE_BUILTINS),
        }

    def seval(self, src):
        self.calls += 1
        self.depth += 1
        if self.calls > MAX_CALLS or self.depth > MAX_DEPTH:
            raise RuntimeError(
                f"limits exceeded (calls={self.calls}, depth={self.depth})")
        try:
            tree = ast.parse(src, mode="eval")
            code = compile(tree, "<pyf-layer>", "eval")
            value = eval(code, self.globals, {})  # noqa: S307 — restricted ns
            self.layers.append((self.depth, "OK", repr(value)[:120], src))
            return value
        except (NameError, SyntaxError, TypeError, AttributeError, KeyError,
                IndexError, ValueError, ZeroDivisionError, RecursionError,
                RuntimeError, OverflowError, MemoryError, FloatingPointError,
                AssertionError, ImportError, NotImplementedError) as e:
            self.layers.append((self.depth, f"{type(e).__name__}",
                                str(e), src))
            self.payloads.append((type(e).__name__, src))
            return src
        finally:
            self.depth -= 1

    def sexec(self, src):
        """Never executes. Captures as payload (mirrors real exec return None)."""
        self.calls += 1
        self.payloads.append(("exec", src))
        return None

    def run_file(self, src_text):
        tree = ast.parse(src_text, mode="eval")
        code = compile(tree, "<ohfrick>", "eval")
        return eval(code, self.globals, {})  # noqa: S307 — restricted ns


def main():
    src = SRC_PATH.read_text()
    decoder = PythonFuckDecoder()
    try:
        result = decoder.run_file(src)
        print("top-level result:", repr(result)[:400])
        print("result type:", type(result).__name__)
    except Exception as e:
        print(f"top-level exception: {type(e).__name__}: {e}")

    print(f"eval calls: {decoder.calls} | max depth: {max((d for d, *_ in decoder.layers), default=0)}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for i, (d, kind, res, text) in enumerate(decoder.layers):
        (OUT_DIR / f"layer_{i:04d}_d{d:03d}_{kind}.txt").write_text(text)
    for i, (kind, text) in enumerate(decoder.payloads):
        (OUT_DIR / f"payload_{i:03d}_{kind}.txt").write_text(text)
    print(f"layers logged: {len(decoder.layers)} | payloads: {len(decoder.payloads)}")

    if decoder.payloads:
        print("\n=== FINAL PAYLOAD(S) ===")
        for kind, text in decoder.payloads[-5:]:
            print(f"--- [{kind}] ---")
            print(text)
            print()

    # Print a few interesting intermediate layers for the audit trail
    print("=== INTERESTING LAYERS (short OK strings) ===")
    for d, kind, res, text in decoder.layers:
        if kind == "OK" and isinstance(res, str) and res.startswith("'") and len(text) < 300:
            print(f"d{d} {res[:100]}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
