# SOLVE LOG — ringtrue

**Binary**: /home/kaizo/challenges/rev/cyber-apocalypse-ctf/ringtrue/ringtrue
**SHA256**: 8014ba38b5203ab41d8b442af1f380af38ca57fcae676e8788aba743b17d9129
**Status**: SOLVED
**Flag**: HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}
**Last Updated**: 2026-07-25

---

## Approach Queue

| # | Slug | Tier | Status | File |
|---|---|---|---|---|
| 01 | z3_mlp_solver | 2 | SOLVED | approaches/approach_01_z3_mlp_solver.md |

---

## Handoff Notes

> SOLVED. Inputs 83 97 108 116 67 114 119 110 ("SaltCrwn") produce correct MLP output.

---

## Evidence Summary

- 2026-07-25: objdump — ELF64 x86-64, not stripped, PIE, MLP 8-8-8-8 validation
- 2026-07-25: Static analysis — 3-layer MLP (int8 weights, int32 biases, int64 arithmetic, leaky ReLU)
- 2026-07-25: Static analysis — SHA-256 of input bytes XOR VOW_CIPHER → flag
- 2026-07-25: Z3 solver — Int type solved in 0.4s, inputs = [83, 97, 108, 116, 67, 114, 119, 110]
- 2026-07-25: Binary verification — "IT RINGS TRUE", flag = HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}
