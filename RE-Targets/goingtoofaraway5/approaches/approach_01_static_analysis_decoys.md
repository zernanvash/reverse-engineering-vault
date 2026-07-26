# Approach 01 — Static Analysis of Decoy Strings

**Slug**: static_analysis_decoys
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 30 min
**Tier**: 1
**Tools**: GhidraMCP, Python, Unicorn emulator

---

## Evidence Basis

- PE32 binary has only 3 imports (GetStdHandle, WriteFile, ExitProcess) — purely output
- 101 fake flag strings in .data section, all newline-separated
- 5 string addresses pushed in success code path: 0x4034f2, 0x403184, 0x4034a3, 0x403013, 0x40304c
- Challenge named "goingtoofaraway5" — number 5 is significant
- Code heavily obfuscated with 15 NOP bytes and junk instructions forming infinite loops
- String at 0x40304c = "This_is_totally_flag" — uniquely claims to be the real flag

---

## Strategy

The challenge is purely a decoy/hidden-string challenge in the "junior_crypt" category. The obfuscation is intentionally trivial (just NOP fills + infinite loops from junk CMP/JZ). The real flag is hidden among 101 decoy strings. Challenge name "goingtoofaraway5" directs you to the 5th string (1-indexed), which literally reads "This_is_totally_flag".

---

## Steps

1. Run triage: file type, strings, imports, sections
2. Import into GhidraMCP and analyze code flow
3. Identify success block at 0x401169 with 5 PUSH addresses
4. Extract .data section contents and enumerate all fake flag strings
5. Map each pushed address to its string
6. Index the 5th pushed string = "This_is_totally_flag"
7. Verify by patching and emulating: patch 3 instructions (JNZ at 0x40105C, JMP at 0x4010B5, JMP at 0x401132)
8. Emulate patched binary to confirm output

---

## Expected Output

The flag "This_is_totally_flag" — the only string that truthfully claims to be the flag.

---

## Abort Criteria

N/A — approach was PENDING, now SOLVED.
