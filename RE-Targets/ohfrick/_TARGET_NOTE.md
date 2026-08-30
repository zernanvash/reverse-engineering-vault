---
target: code.py
sha256: 7bce000b719af91c5a4f23757a8a7e7c1b4591724f5d9dea482228f34cce448c
format: python-source (obfuscated single expression)
arch: python3.12 (CPython)
bits: n/a
endian: n/a
entry: top-level eval expression
stripped: true (obfuscated, no identifiers beyond eval/str)
protections:
  pie: false
  nx: false
  canary: false
  relro: none
entropy_status: normal (text; obfuscation is logic-level, not packed)
logic_type: mixed (string-building obfuscation -> input validation)
confidence: high
status: solved
flag: "e50t3r1c_sn4k3"
---

## Analysis Log

### 2026-08-17 — PythonFuck layered decode (SOLVED)

Evidence:
- Source: file analysis + restricted-AST evaluation
- Source: repr-faithful eval shim decoder (artifacts/deobfuscate_v2.py)
- Key facts: file = eval(A)(B); 527 eval calls; single final payload
  captured via exec shim: a 14-char validator printing "o"+f[-2];
  constraints force f = "e50t" + f[4] + "r1c_sn" + f[11] + "k3" with
  f[4]+1 == f[11] even; 4 valid inputs, all verified on the binary;
  only "e50t3r1c_sn4k3" reads as leetspeak "esoteric_snake".

Decision:
- entropy_status: normal
- logic_type: mixed
- tools: Python ast, custom layered evaluator, subprocess verification
- block: solved in one BUILD session
- confidence: high

Next action:
- None. Target complete. Flag verified against original binary.
