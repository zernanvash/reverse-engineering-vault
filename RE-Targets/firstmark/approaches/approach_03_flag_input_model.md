# Approach 03 — Flag Input Symbolic & Inversion Solver

**Slug**: flag_input_model
**Status**: PENDING
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, Z3, Custom RV32I Emulator

---

## Evidence Basis

- `validate` loop (`0x200000d0` .. `0x20000150`) loads `input[i]` from buffer `s0` passed into `validate(input_buf)`.
- Previous approaches 01 & 02 assumed `input[i] == 0` for all 16 iterations, creating a false contradiction for pure custom ops.
- `key3` (`[0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59, 0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]`) is the target byte array evaluated by `OP_D` in each iteration.
- `chain` initialized to `0xa5` (`a2` at `0x200000f4`) and updated with the 32-bit output of `OP_C` via `mv a2, a0`.
- `key1` (`[3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]`) supplies `rs2` selector (`key1[i] & 7`) to `OP_A`.
- `key2` (`[3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]`) supplies `rs2` parameter to `OP_B`.

---

## Strategy

Model `input[0..15]` as unknown 8-bit / 32-bit flag characters (`flag[i]`).
Evaluate combinations of candidate operations for `OP_A`, `OP_B`, `OP_C` from `{XOR, ADD, SUB, ROL, ROR, OR, AND}` where `OP_D` checks `OP_C_result & 0xff == key3[i]`.
For each valid candidate combination:
1. Invert `OP_C`, `OP_B`, `OP_A` from `key3[i]` and `chain[i]` to find `flag[i]`.
2. Check if the resulting 16-byte `flag` consists of printable ASCII characters or fits flag patterns (`HTB{...}`).
3. Verify the flag in the custom emulator `emu_firstmark.py`.

---

## Steps

1. Create solver script `artifacts/solver_04_flag_input.py`.
2. Iterate through all combinations of algebraic ops for `(OP_A, OP_B, OP_C)`.
3. For each candidate op set, compute `flag[i]` for `i = 0..15` using chain propagation.
4. Filter solutions for printable ASCII text and HTB/flag format patterns.
5. Verify candidate flag in `emu_firstmark.py` by setting input buffer memory.

---

## Expected Output

Valid 16-byte flag string (or printable text) that satisfies all 16 `OP_D` checks and executes cleanly in `emu_firstmark.py`.

---

## Abort Criteria

- All standard ALU operation combinations across `(OP_A, OP_B, OP_C)` are tested with variable `flag[i]` and none produce a printable 16-byte flag.
- Inverting `OP_C` output yields unconstrained or degenerate inputs across all iterations.
