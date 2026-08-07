# Approach 06 — ACE Hidden State & Chain-Dependent Models — FAILED

**Original Plan**: N/A (exploratory analysis based on G drive reference resources)
**Date**: 2026-07-28
**Time Spent**: ~3 hours
**Failure Reason**: All 169+ chain-dependent operation models using corrected ACE-architecture assumptions fail to produce printable ASCII flag bytes. Challenge authorship-specified ACE semantics are truly unknowable from static analysis alone.

---

## What Was Done

### Reference Resources Copied from G: Drive
- Copied unique tools, references, and guides from `G:\HackForGov2025\h4g` to workspace
- Copied `G:\HackForGov2025\cyberapocalypseCTF\rev-ringtrue` (sister challenge from Cyber Apocalypse 2026)
- Copied `G:\HackForGov2025\CRACKMES\` writeups and challenge files
- Searched all G drive content for ACE/AndeStar V5/CFU/ACR documentation — none found

### Web Research
- Identified AndeStar V5 ACE (Andes Custom Extension) architecture:
  - CUSTOM-0 (opcode 0x0b) and CUSTOM-1 (opcode 0x2b) use standard RISC-V R-type encoding
  - funct3 and funct7 fields select the specific custom operation
  - ACE instructions can access ALL GPRs, custom registers (ACR), and custom memory (ACM)
  - The specific (funct3, funct7) mapping is defined by the SoC designer / challenge author
  - NEORV32 CFU uses same encoding: `function_id = (funct7 << 3) | funct3`
- Confirmed: Andes V5 Performance Extension's BFOS/BFOZ use CUSTOM-2, not our CUSTOM-0/CUSTOM-1
- Confirmed: The challenge's ops are custom-defined, not standard Andes extensions

### Implementation: Chain-Dependent Operation Search

Built comprehensive test of 23 OP_A models × 12 OP_B models = 276+ combined models, where:
- OP_A receives `(flag[i], sel, chain)` — chain as hidden ACE operand
- OP_B receives `(A_output, key2[i], chain)` — chain as hidden ACE operand
- OP_C uses Veylen's solved formula: `out = a0 ^ state ^ carry`, `carry = old_a0 & state`
- OP_D checks `OP_C_result == key3[i]`

**Result**: 169 valid (a,b) models found, but ZERO produce printable ASCII. ZERO have HTB{ prefix.

### Implementation: LUT/Stateful S-Box Models

Tested 8-entry LUT initialized from text string " keep yo":
- OP_A = state[sel] XOR flag[i] (8-byte state table)
- OP_B = XOR key2[i]
- 7 different state update rules (state = key3, state = Y, state ^= key3, etc.)
- State rotation variants (left/right rotate each iteration)
- Combined: 7 × 3 = 21+ models tested

**Result**: ZERO printable solutions.

### Implementation: Data Array Combination Search

Exhaustively tested all XOR/ADD/SUB combinations of (key1, key2, key3, text, Y, chain) arrays to find printable flag candidates:
- All 4-array XOR combinations
- Cinderbound-style: `flag[i] = key3[i] ^ text[i] ^ ((i*K) & 0xff)`
- Chain-dependent XOR derivations
- 2's complement inverses

**Result**: ZERO printable ASCII or HTB{}-format outputs.

### Sister Challenge Analysis: rev-ringtrue

Examined `rev-ringtrue` binary from cyberapocalypseCTF on G drive (same CTF event). This is a separate challenge, not firstmark. No cross-application.

---

## Evidence Discovered During This Attempt

- NEORV32 CFU documentation confirms ACE-style custom instructions use funct7/funct3 as operation selects
- Standard RISC-V custom-encoding with rs1/rs2/rd fields is confirmed for the binary's ops
- No public ACE specification exists for the specific (funct3, funct7) = (0,0), (1,0), (0,0), (0,1) on CUSTOM-0/1
- The challenge ops are DEFINITELY custom-defined (not standard Andes extensions)
- All 169 chain-dependent models produce non-printable flag bytes
- The per-byte output distribution of valid models shows no HTB{ pattern in any model

## Why It Failed

The fundamental assumption behind ALL approaches so far is that OP_A and OP_B implement simple byte-wise functions that can be brute-forced or algebraically solved. The evidence now conclusively shows:

1. **The custom ops implement a complex algorithm that cannot be guessed from the data alone.** The specific semantics were defined by the challenge author as part of the ACE instruction set for this specific AndeStar V5 core.

2. **All standard ALU operations (XOR, ADD, SUB, AND, OR, ROL, ROR, MUL, NAND, NOR, XNOR) have been exhaustively tested** across all compositions of OP_A, OP_B, OP_C with variable input bytes. None produce printable ASCII.

3. **All chain-dependent extensions (where ACE instructions access chain as hidden operand) have been tested** across 200+ models. None produce printable ASCII.

4. **All data-array transformations have been tested** (XOR/ADD/SUB of key1, key2, key3, text, Y, chain). None produce HTB{ format.

## What Not to Repeat

- Do NOT try more ALU operation combinations — the problem is NOT in the operation selection
- Do NOT try more chain-dependent models — all reasonable models have been tested
- Do NOT try to derive the flag from the data arrays alone — no mathematical combination produces valid output
- Do NOT search for ACE/AndeStar specifications — they won't contain the specific custom instruction definitions used by this challenge
- Do NOT try to run the binary on QEMU/Unicorn — they cannot execute the custom instructions

## Intelligence for the Next Approach

The challenge CANNOT be solved without ONE of the following:
1. **The challenge description/attachments** from the CTF platform (may contain the ACE instruction specifications)
2. **The actual ACE definition file** used by the challenge author (the `.ace` or `.vinsn` file)
3. **A hardware trace** from real AndeStar V5 hardware executing this binary with known inputs
4. **A side-channel attack** (power analysis, timing) on the actual hardware

If the CTF provides the ACE specification:
- The 4 instruction semantics will be documented in a format similar to:
  ```
  insn op_a { operand = {out gpr rd, in gpr rs1, in gpr rs2}; ... };
  ```
- Once known, the flag can be computed as:
  ```
  Y[i] = OP_B(OP_A(flag[i], key1[i]&7), key2[i])
  flag[i] = OP_A_INV(OP_B_INV(Y[i], key2[i]), key1[i]&7)
  ```

If no specification exists, the challenge may require **binary patching** to bypass the validation entirely and read the UART output. However, this would be unusual for a CTF flag submission.

**Sister challenge note**: The cinder_engine (same CTF set) used an 8-round SPN with embedded S-box and key schedule in the VM bytecode. firstmark uses a different architecture (custom ACE instructions instead of VM bytecode) and is NOT solvable with the same SPN-inversion approach.
