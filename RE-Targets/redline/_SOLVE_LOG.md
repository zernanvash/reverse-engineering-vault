# SOLVE LOG — redline

**Binary**: `/home/kaizo/thryvectf/rev/redline/redline`
**SHA256**: `9c5d8af636748bbcc4a014b5271921155ee70a4a722c55ccdba29116287b85aa`
**Status**: SOLVED
**Flag**: `ThryveCTF{red_black_relays_dont_lie}`
**Last Updated**: 2026-08-15

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | circuit_anf | SOLVED | approaches/approach_01_circuit_anf.md |

---

## Handoff Notes

- Challenge solved on Approach 01 via Circuit Algebraic Normal Form (ANF) reduction over GF(2) and parity-accelerated Gaussian elimination.
- Flag verified against original binary `/home/kaizo/thryvectf/rev/redline/redline`:
  `echo -n "ThryveCTF{red_black_relays_dont_lie}" | ./redline`
  Returned `consensus: ACCEPTED`.

---

## Evidence Summary

- 2026-08-15: Binary is a 64-bit statically linked, stripped ELF (`0x400000`) with NX enabled and No PIE.
- 2026-08-15: `main` at `0x00401780` reads 36 bytes (`0x24`), expands 288 bits into dual-rail wire state, and dispatches 2,972 gate operations from `0x4a14a0` to `0x4ace60`.
- 2026-08-15: 320 output checks at `0x47ec00` are validated against 320 target bits at `0x47ef20`.
- 2026-08-15: Polynomial propagation proves all output wires are degree $\le 2$ in $\text{GF}(2)$, yielding 160 linear equations and 160 quadratic equations.
- 2026-08-15: Linear rank over GF(2) with 7-bit ASCII constraints is 231 (57 free variables). Adding flag format `ThryveCTF{...}` brings rank to 432 (16 free variables).
- 2026-08-15: Verified flag `ThryveCTF{red_black_relays_dont_lie}` satisfies all 320 circuit output constraints and passes native execution.
