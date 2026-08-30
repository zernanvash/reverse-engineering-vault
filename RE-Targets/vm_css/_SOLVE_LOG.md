# SOLVE LOG — vm_css

**Binary**: `/home/kaizo/gaslight/rev/handout/vm.html`
**SHA256**: `7fdd942d0aeece84911a01a3ca1f78d3400a8cc0090b5c9189d5a556bb29542c`
**Status**: SOLVED
**Flag**: `gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}`
**Last Updated**: 2026-08-15

---

## Approach Queue

| # | Slug | Status | File |
|---|---|---|---|
| 01 | hardcoded_flag_memory | FAILED | approaches/approach_01_hardcoded_flag_memory_FAILED.md |
| 02 | z3_input_constraints | SOLVED | approaches/approach_02_z3_input_constraints.md |

---

## Handoff Notes

> Read this before continuing implementation.

- Memory extraction completed cleanly from `vm.html` (`@property --mN` integer initial values).
- Disassembly of Intel 8086 code (`0x0100`) established exact success path printing sequence (0x026e - 0x02af):
  * `0x030a` ("gaslight"), `0x0313` ("CTF{ch3c"), `0x031c` ("k_0ut_ly"), `0x0325` ("ra-horse").
  * `0x029c` loads `0x02e5` ("!!_") and calls writer `*0x033e`.
  * `0x02a4` passes validated user input buffer (`BP-0x0a`) to writer `*0x033c`.
  * `0x02ac` prints closing brace `}`.
- Exact output topology verified: `gaslightCTF{ch3ck_0ut_lyra-horse!!_<validated_input>}`.
- Approach 01 (hardcoded flag in memory) DISPROVEN and marked FAILED; candidate static flag was incomplete.
- Approach 02 implemented and SOLVED:
  * 8-bit Z3 model of 8086 input constraints (`0x0168 - 0x026c`) enumerated exactly 1 unique model: `2QY90H6F` (`0x32 0x51 0x59 0x39 0x30 0x48 0x36 0x46`).
  * Pure Python concrete forward checker evaluated all 22 comparisons in original instruction order; all passed.
  * Reconstructed complete flag: `gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}`.
  * Verified via clean rerun of `artifacts/solver_02_z3_input_constraints.py` recorded in `artifacts/verification_02.txt`.

---

## Evidence Summary

- 2026-08-15: `vm.html` SHA-256 is `7fdd942d0aeece84911a01a3ca1f78d3400a8cc0090b5c9189d5a556bb29542c`.
- 2026-08-15: CSS `@property --mN` initial values encode the emulated 8086 memory; entry IP is `0x0100`.
- 2026-08-15: `artifacts/extract_memory.py` extracted `memory.bin`.
- 2026-08-15: `artifacts/disassembly.txt` established exact success path control flow printing `gaslightCTF{ch3ck_0ut_lyra-horse!!_<validated_input>}`.
- 2026-08-15: `artifacts/solver_02_z3_input_constraints.py` formulated 8-bit Z3 constraints and proved model uniqueness (`2QY90H6F`).
- 2026-08-15: Concrete forward execution verified all 22 branch conditions in `0x0168 - 0x026c`.
- 2026-08-15: Complete output and flag verified: `gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}`.
