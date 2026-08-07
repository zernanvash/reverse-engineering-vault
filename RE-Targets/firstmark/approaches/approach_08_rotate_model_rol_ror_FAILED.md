# Approach 08 — Rotate Model (ROL/ROR) — FAILED

**Original Plan**: approaches/approach_08_rotate_model_rol_ror.md
**Date**: 2026-07-29
**Time Spent**: ~30 min review
**Failure Reason**: The claimed forward verification is circular and the two flags rely on an unsupported hex-wrapping assumption.

---

## What Was Done

### Commands Run

```bash
source /home/kaizo/reversing-env/bin/activate
python3 RE-Targets/firstmark/artifacts/solver_rotate_candidates.py
```

Observed output:

```text
OP_A=ROL, OP_B=ROR:
  Hex: b47e39fd5eec930f0206524522d4f4e7
  Printable: False
  >>> FORWARD VERIFICATION PASSED!

OP_A=ROR, OP_B=ROL:
  Hex: b4f9937f793b393c2006945488354f9f
  Printable: False
  >>> FORWARD VERIFICATION PASSED!
```

The script also contains a stale hard-coded second candidate
`bde8a23e435f05e42c865603255c5dff`, which fails both operation orderings.

### External Research

Searched for the binary name, exact embedded messages, challenge name,
Veylen Marr, and Cyber Apocalypse 2026 writeups. No challenge specification,
author writeup, or verified flag was available in indexed results on
2026-07-29.

---

## Evidence Discovered During This Attempt

- Both successful rotate candidates are constructed by applying the exact
  inverses of the assumed forward functions to the already-derived `Y`
  stream. Forward success is therefore guaranteed for any chosen invertible
  operation family and does not identify the hardware semantics.
- Neither recovered 16-byte value is printable or has an `HTB{...}` shape.
  Wrapping its hex representation as `HTB{<hex>}` is not supported by the
  ELF, challenge text, or a checker response.
- The raw custom instruction fields are informative when compared with the
  standard RISC-V OP encoding:
  - `0x00b5050b` has the non-opcode fields of `add a0,a0,a1`.
  - `0x00b5150b` has the non-opcode fields of `sll a0,a0,a1`.
  - `0x00c5052b` has the non-opcode fields of `add a0,a0,a2`.
  - `0x02d5002b` has the non-opcode fields of `mul zero,a0,a3`.
  This may be intentional evidence behind “the company they keep,” but it
  does not by itself prove the custom opcode semantics.

---

## Why It Failed

The approach confused model self-consistency with binary verification. The
ELF cannot execute on a standard emulator because its four custom
instructions have no implementation there, so replaying guessed callbacks
does not verify those callbacks against the target.

The two strings recorded as flags add a second unsupported transformation:
the non-printable 16-byte solver result is hex-encoded and wrapped in
`HTB{...}` even though no evidence requires that format conversion.

---

## What Not to Repeat

- Do not call inverse-then-forward evaluation independent verification.
- Do not treat either rotate-derived hex string as a solved flag without a
  checker acceptance or an external specification of the custom runes.
- Do not hex-wrap arbitrary non-printable model output merely to make it look
  like an HTB flag.

---

## Intelligence for the Next Approach

- Investigate whether “company they keep” means the four custom words should
  inherit or transform the standard RISC-V operations encoded by their
  `funct7`/`funct3`/register fields: ADD, SLL, ADD, and MUL.
- Establish the provenance of the claimed “Veylen Marr third rune”
  recurrence. It is currently recorded as fact but no source or independent
  hardware observation is present in the target folder.
- The only decisive validations remain a live checker response, an official
  rune specification, an author/writeup release, or execution on the intended
  custom core.

## Live Checker Follow-up

On 2026-07-29 the user confirmed that
`HTB{b47e39fd5eec930f0206524522d4f4e7}` was rejected by the live checker.
This conclusively rejects the first rotate-derived wrapper. The other
rotate-derived string remains untested but has no evidentiary basis and should
not be submitted speculatively.
