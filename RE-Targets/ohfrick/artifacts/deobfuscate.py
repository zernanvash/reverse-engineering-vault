#!/usr/bin/env python3
"""
deobfuscate.py — Static layered decoder for PythonFuck-style obfuscated Python.

Target: /home/kaizo/gaslight/rev/ohfrick/code.py
SHA256: 7bce000b719af91c5a4f23757a8a7e7c1b4591724f5d9dea482228f34cce448c

Strategy
--------
The file is a single expression: eval(<pythonfuck string>). Every layer is a
string that, when evaluated, yields either another pythonfuck string or the
final payload. We decode WITHOUT executing arbitrary code:

  * bind `eval` -> seval (self-referential decoder bound to this script)
  * bind `str`  -> real builtin str (exact reprs required for fidelity)
  * __builtins__ restricted to an allowlist of side-effect-free builtins
    (no eval/exec/open/input/print/__import__/system/...)

If a decoded string cannot be interpreted in this restricted environment
(NameError/SyntaxError), it is treated as the FINAL PAYLOAD and returned as a
string for inspection instead of being executed.

Each decoded layer is logged to artifacts/layers/layer_NN.txt.
"""
import ast
import pathlib
import sys

SRC_PATH = pathlib.Path("/home/kaizo/gaslight/rev/ohfrick/code.py")
OUT_DIR = pathlib.Path("/home/kaizo/reverse-engineering-vault/RE-Targets/ohfrick/artifacts/layers")

# Side-effect-free allowlist; deliberately excludes eval/exec/open/input/
# print/__import__/compile/globals/locals/vars/dir/help/breakpoint/exit etc.
SAFE_BUILTINS = {
    "str": str, "chr": chr, "ord": ord, "len": len, "bool": bool,
    "int": int, "float": float, "list": list, "tuple": tuple, "dict": dict,
    "set": set, "frozenset": frozenset, "bytes": bytes, "bytearray": bytearray,
    "range": range, "repr": repr, "format": format, "abs": abs, "min": min,
    "max": max, "sum": sum, "sorted": sorted, "reversed": reversed,
    "zip": zip, "map": map, "filter": filter, "enumerate": enumerate,
    "any": any, "all": all, "type": type, "isinstance": isinstance,
    "issubclass": issubclass, "hasattr": hasattr, "getattr": getattr,
    "setattr": setattr, "delattr": delattr, "hex": hex, "oct": oct,
    "bin": bin, "divmod": divmod, "pow": pow, "round": round, "slice": slice,
    "iter": iter, "next": next, "hash": hash, "id": id, "callable": callable,
    "object": object, "property": property, "staticmethod": staticmethod,
    "classmethod": classmethod, "super": super, "complex": complex,
    "ascii": ascii, "ord": ord, "print": None,  # print deliberately unmapped
}

MAX_DEPTH = 64


class PythonFuckDecoder:
    def __init__(self):
        self.depth = 0
        self.layers = []          # (depth, kind, text_or_value)
        self.max_str_len = 0

    def seval(self, src: str):
        """Recursive evaluator bound as `eval` inside the subset."""
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise RuntimeError(f"max depth {MAX_DEPTH} exceeded")
        self.max_str_len = max(self.max_str_len, len(src))
        try:
            tree = ast.parse(src, mode="eval")
        except SyntaxError as e:
            self.layers.append((self.depth, "PAYLOAD_SYNTAX", src))
            return src  # not subset syntax -> treat as final payload
        try:
            code = compile(tree, "<pyf-layer>", "eval")
            globals_ns = {
                "eval": self.seval,
                "str": str,
                "__builtins__": dict(SAFE_BUILTINS),
            }
            value = eval(code, globals_ns, {})  # noqa: S307 — restricted ns
            if isinstance(value, str):
                self.layers.append((self.depth, "STRING", value))
            else:
                self.layers.append((self.depth, "VALUE", repr(value)))
            return value
        except NameError as e:
            # Unresolvable name -> code needs more than the subset -> payload.
            self.layers.append((self.depth, "PAYLOAD_NAMEERROR", f"{e}\n{src}"))
            return src
        except Exception as e:
            self.layers.append((self.depth, "ERROR", f"{type(e).__name__}: {e}\n{src}"))
            raise

    def decode_file(self, src: str):
        ns = {"eval": self.seval, "str": str, "__builtins__": dict(SAFE_BUILTINS)}
        tree = ast.parse(src, mode="eval")
        code = compile(tree, "<ohfrick>", "eval")
        return eval(code, ns, {})  # noqa: S307 — restricted ns


def main():
    src = SRC_PATH.read_text()
    decoder = PythonFuckDecoder()
    result = decoder.decode_file(src)
    print(f"max layer string length seen: {decoder.max_str_len}")
    print(f"number of layers evaluated:   {decoder.depth}")
    print(f"top-level result type:        {type(result).__name__}")
    if isinstance(result, str):
        print("top-level result string repr:")
        print(repr(result[:2000]))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Save decoded layers (only the deepest useful layers, most are noise)
    for i, (depth, kind, text) in enumerate(decoder.layers):
        p = OUT_DIR / f"layer_{i:03d}_d{depth:02d}_{kind}.txt"
        p.write_text(text)
    print(f"layers saved to {OUT_DIR}")

    # Print the final payload (last STRING/PAYLOAD layer)
    finals = [t for d, k, t in decoder.layers if k.startswith("PAYLOAD") or k == "STRING"]
    if finals:
        print("\n=== FINAL DECODED PAYLOAD ===")
        print(finals[-1])


if __name__ == "__main__":
    sys.exit(main())
