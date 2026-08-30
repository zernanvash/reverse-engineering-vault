# Approach 01 — Emulate Custom Bytecode VM & Solve with Z3 / Python

**Slug**: emulate_vm_z3
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python 3, Z3, GhidraMCP, GDB / PWNTools / Custom VM Emulator

---

## Evidence Basis

- `main` (0x00102310) takes 13 lines of input from stdin, each line must be exactly 13 characters long.
- Each line is passed to `FUN_00103bf0` along with round index `0..12`, current state, and anti-debug flag `uVar6`.
- `FUN_00103bf0` decodes and executes round-specific VM instructions from `DAT_00106810`.
- The VM checks 13 bytes of input against bitwise / arithmetic constraints and returns 0 on success.
- Once all 13 rounds return 0, `FUN_001045a0` decrypts and outputs the flag.

---

## Strategy

Model `FUN_00103bf0` VM instruction interpreter or symbolicate the 13 input bytes using Z3 / Python for each round (or emulate `FUN_00103bf0` using Unicorn / GDB / symbolic execution / Python Z3 solver). Reconstruct the 13 inputs, feed them into the binary or solver script, and extract the flag.

---

## Steps

1. Extract the binary's memory structures (`DAT_00106810`, `DAT_001063c0`, `DAT_00106340`, `DAT_00106300`, `DAT_001062d0`, `DAT_00106760`, `DAT_00114010`, `DAT_00114018`) or write a C/Python script to emulate `FUN_00103bf0`.
2. Model each of the 13 round VM checks as Z3 constraints or symbolic execution.
3. Solve for all 13 13-byte input strings.
4. Pass the 13 input strings to the binary or Python decryptor (`FUN_001045a0`) to verify and print the flag.

---

## Expected Output

13 valid 13-character input strings that unlock all 13 doors and trigger `fwrite(&local_248, 1, 0x1fa, stdout)` in `FUN_001045a0` to print the CTF flag.

---

## Abort Criteria

- If Z3 constraints are unsat or state propagation fails across rounds.
- If anti-debug checks cannot be neutralized statically.
