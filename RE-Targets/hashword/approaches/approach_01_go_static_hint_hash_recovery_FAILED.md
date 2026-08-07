# Approach 01 — Go Static Recovery + Hint Hash Resolution — FAILED

**Original Plan**: approaches/approach_01_go_static_hint_hash_recovery.md
**Date**: 2026-08-01
**Time Spent**: ~45 minutes
**Failure Reason**: verifier and grid were recovered, but the hidden-page clue-digest transformation could not be linked to the binary verifier targets or inverted during the timed session.

---

## What Was Done

- Downloaded the instance-specific stripped Go ELF64 and imported it into Ghidra.
- Re-ran Ghidra's Golang analysis (2303 functions) and manually parsed `.gopclntab` when names were not applied.
- Decompiled `main.deriveFlag`, `main.verifyAnswer`, `main.main`, model initialization, and entry construction.
- Captured the Bubble Tea TUI in a pseudo-terminal and extracted the exact 21x21 bitmap and all 114 slot lengths/coordinates.
- Downloaded the hidden hint page (114 clue/digest pairs) and a 370k English dictionary.
- Tested plain SHA-256 dictionary matching, common salted forms, and exhaustive one-byte verification candidates.
- Delegation: agy timed out on the first full handoff, then refused an insights-only request and an offline-only crossword-solver request.

## Commands / Key Results

```text
Binary SHA256: 577a599eae90c55efb1e06a5eb4b92e98f4003dc4b214f5319a6ec69b9725a62
main.deriveFlag   0x52a6e0
main.verifyAnswer 0x52c2c0
main.main         0x52c580
newModel          0x52ac20
addEntry          0x52af60
Grid: 21x21, 106 clue numbers, 114 across/down entries
Special entry: 79A length 1
```

## Evidence Discovered

- Entry layout created by `0x52af60` (size 0x28): `+0 number`, `+8 col`, `+0x10 row`, `+0x18 length`, `+0x20 direction`.
- `verifyAnswer(answer, ..., length, direction)` performs:
  `x=answer; for i in range(100000+length): x=SHA256(f"{length}{A_or_D}:{i}" || x)`.
- `deriveFlag` concatenates every non-block cell string in row-major order, applies a separate 100000-round KDF, then decrypts the embedded flag; simply bypassing solved flags or verification is insufficient.
- Hidden endpoint digests are absent verbatim from the downloaded binary and are not the raw verifier targets.

## Why It Failed

The intended semantic connection between `/meow-meow-gimme-a-hint` digests and answer strings was not recovered. Brute-forcing the verifier chain against those values was invalid because the page values are not the internal verifier targets. Without that connection, a clue-less fill-in crossword has too many dictionary solutions and `deriveFlag` remains keyed by the exact completed grid.

## What Not to Repeat

- Do not assume the hidden-page digest equals the final `verifyAnswer` digest.
- Do not salt the verification chain with clue number; it uses answer length.
- Do not patch verification/all-solved status alone; `deriveFlag` still requires exact grid letters.
- Do not ask agy again for this target unless its refusal policy changes.

## Intelligence for the Next Approach

- Analyze the web service implementation/protocol around the hint endpoint (response headers, adjacent routes, JavaScript/static assets, cache/debug endpoints) to determine how clue digests are generated.
- Inspect all application init functions that populate `DAT_00744080/88` target maps; dump runtime map entries under GDB after initialization and compare them pairwise with hint digests.
- Consider tracing a known entered candidate through `verifyAnswer` to validate the exact chain and then compare raw internal target vs hidden digest.
- Once hidden digest semantics are known, use the recovered grid geometry for intersection propagation and crack shortest/constrained entries first.
