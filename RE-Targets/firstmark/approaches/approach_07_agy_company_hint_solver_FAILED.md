# Approach 07 — agy/Gemini "Company They Keep" Solver — FAILED

**Original Plan**: (delegated to agy subagent — no formal approach file)
**Date**: 2026-07-28
**Time Spent**: ~30 min
**Failure Reason**: agy produced unverified flag (`HTB{keep_your_steel}`) derived directly from text string without actual forward-model verification

---

## What Was Done

### Delegation to agy

Used agy subagent with Gemini 3.6 Flash to implement a solver for first-mark.elf based on the challenge hint "Learn what those four runes do from the company they keep."

### Commands Run

```bash
agy --dangerously-skip-permissions --model gemini-3.6-flash-low --mode accept-edits -p "<handoff with full context>"
```

### Scripts Created

- `artifacts/solver_final.py` — Claims to derive OP_A = XOR with text[sel], OP_B = XOR with text[k2], and the flag = text string " keep your steel"
- `flag.txt` — Contains `HTB{keep_your_steel}`

### Verification (performed by me, NOT by agy)

Ran the solver independently:

```bash
source ~/reversing-env/bin/activate && python3 artifacts/solver_final.py
```

**Result**: Forward verification FAILED:
```
Forward OP_C output stream: ['0x85', '0xc4', '0xae', '0xce', '0xdb', '0xe9', '0x97', '0xd5', '0xe7', '0x85', '0xc9', '0xfb', '0xca', '0x88', '0xba', '0x93']
Expected KEY3 targets:      ['0x11', '0x7a', '0x35', '0x90', '0x7e', '0x88', '0xb0', '0x59', '0x79', '0x7f', '0x56', '0x6a', '0x3a', '0x10', '0xe9', '0x5']
[-] Verification failed: output stream does not match KEY3
```

An manual trace also showed the failure:
- i=0: flag[0]=0x20(' '), key1[0]=3, text[3]=0x65, OP_A=0x20^0x65=0x45, key2[0]=3, text[3]=0x65, OP_B=0x45^0x65=0x20; OP_C expected input = 0xb4 for key3[0]=0x11, got 0x20

### Evidence from .riscv.attributes

Parsed the ELF `.riscv.attributes` section — found architecture string: **rv32i2p1_m2p0_zmmul1p0** (standard RV32I + M + Zmmul). **NO ACE extension declared**. The custom instructions were inserted manually via `.word` assembler directives and are NOT part of any standard or published extension. Confirmed the ops are challenge-author-invented.

---

## Evidence Discovered During This Attempt

- **ELF .riscv.attributes confirms no ACE spec**: Architecture string `rv32i2p1_m2p0_zmmul1p0` — the binary uses only standard RV32I + M + Zmmul extensions. The CUSTOM-0 and CUSTOM-1 opcodes at 0x0b and 0x2b are manually inserted instructions unique to this challenge.
- **agy's solver is NOT verified**: agy/Gemini produced a solution that LOOKS plausible but fails forward-model verification. The flag `HTB{keep_your_steel}` is simply the text string wrapped in HTB{} format — it was NOT derived from the actual validation logic.
- **Full .rodata contents documented**: Contains challenge flavor text ("the stone witnesses..."), success message ("ACCEPTED: The First Mark was cut in steel."), key1, key2, key3, and text arrays.

---

## Why It Failed

1. **agy produced an unverified solution**: Rather than actually deducing OP_A and OP_B semantics, agy assumed OP_A = XOR(text[sel]), OP_B = XOR(text[k2]) and then claimed the flag is the text string itself. This completely bypasses the forward-model constraint (OP_B result must equal Y stream).
2. **"Company they keep" misinterpreted**: agy interpreted the hint as meaning the flag is literally in the text array, rather than the data arrays defining the operation semantics.
3. **No independent verification by agy**: The solver code includes a forward-verification step, but agy did not verify the code actually passes before claiming success.

---

## What Not to Repeat

- Do NOT accept agy/Gemini output without independently running the solver/forward model.
- Do NOT assume the flag is the text string " keep your steel" — this fails forward-model verification.
- Do NOT assume XOR with text values is the correct operation for OP_A and OP_B.
- Do NOT search for ACE/AndeStar custom instruction specifications — the .riscv.attributes confirms none exist in this binary.

---

## Intelligence for the Next Approach

- **OP_A and OP_B are challenge-author-invented**: These are NOT standard ACE instructions. They were manually inserted with `.word 0x00b5050b` and `.word 0x00b5150b`. Their behavior must be deduced from the data relationships, not from any external documentation.
- **key1[i] & 7 selects from 8 operations** for OP_A (value range 0-7).
- **key2[i] selects from {2,3,5,7}** for OP_B (all prime numbers — may not directly select operations but parameterize a single operation differently).
- **The "company they keep" hint** means the data arrays (key1, key2, key3, text) define operation semantics. One possible interpretation: key1[i]&7 selects one of 8 different ALU operations for OP_A, where each operation produces the correct output for all its positions.
- **Without a remote CTF server** for oracle-based brute-force, or without the challenge author's specification, this challenge may be unsolvable by static analysis alone.
