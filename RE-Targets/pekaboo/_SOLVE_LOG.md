# SOLVE LOG — pekaboo

**Binary**: /home/kaizo/thryvectf/rev/black_blood/pekaboo/pekaboo
**SHA256**: 26cf06d1e43748abeaa4ac857bcb4a7a78981f76346070c462ad734612f0c793
**Status**: SOLVED
**Flag**: Thryve{Th3_Bl00d_1s_bl2ck}
**Last Updated**: 2026-08-14

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | emulate_vm_z3 | SOLVED | approaches/approach_01_emulate_vm_z3.md |

---

## Handoff Notes

> Challenge SOLVED via Approach 01.
- Initialized state recovered by simulating ELF `.init_array` functions `_INIT_0`, `_INIT_1`, and `_INIT_2` on `DAT_00114018`.
- For each of the 13 rounds, extracted the custom VM linear parity checks on the 104-bit input from `DAT_00106810` and solved the 104x104 GF(2) system via Gaussian elimination.
- Found that all 13 rounds require the invariant input string `give me blood`.
- Validated inputs against the binary directly, extracting the flag `Thryve{Th3_Bl00d_1s_bl2ck}`.


---

## Evidence Summary

Consolidated facts established across all attempts. Append; never overwrite.

- 2026-08-14: Executable is ELF 64-bit PIE stripped at `/home/kaizo/thryvectf/rev/black_blood/pekaboo/pekaboo`.
- 2026-08-14: `main` is at 0x00102310. It reads 13 rounds of 13-character inputs from stdin.
- 2026-08-14: Round validator `FUN_00103bf0` executes custom bytecode instructions loaded from `DAT_00106810`.
- 2026-08-14: If all 13 rounds pass, `FUN_001045a0` decrypts and prints the flag.
