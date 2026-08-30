# Approach 01 — Hardcoded Flag in Emulated Memory

**Slug**: hardcoded_flag_memory
**Status**: FAILED
**Confidence**: LOW
**Estimated Time**: 5 min
**Tier**: 1
**Tools**: Python static extractor, GNU objdump

---

## Evidence Basis

- `vm.html` CSS: initial IP is decimal `256` (`0x0100`).
- Memory extraction (`artifacts/memory.bin`) revealed string fragments at `0x030a` ('gaslight'), `0x0313` ('CTF{ch3c'), `0x031c` ('k_0ut_ly'), `0x0325` ('ra-horse').

---

## Failure Reason

This approach assumed the complete flag could be assembled purely from hardcoded memory strings. Full disassembly trace of the success printing routine (0x026e - 0x02b2) disproved this hypothesis:

1. `0x029c` loads string at `0x02e5` (`!!_`) and prints it via `*0x033e`.
2. `0x02a4` takes the address of the validated user input buffer at `BP-0x0a` and prints it via `*0x033c`.
3. `0x02ac` prints closing brace `}` via `*0x0340`.

Therefore, the candidate derived purely from hardcoded strings was incomplete. The actual flag requires solving the validation constraints over the user input buffer at `0x0125 - 0x026c`.

See [approaches/approach_01_hardcoded_flag_memory_FAILED.md](file:///home/kaizo/reverse-engineering-vault/RE-Targets/vm_css/approaches/approach_01_hardcoded_flag_memory_FAILED.md) for full failure details and post-mortem analysis.
