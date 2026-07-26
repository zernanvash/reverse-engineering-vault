# The Cinder Engine — Writeup

**Challenge**: Cyber Apocalypse CTF 2026 (Reverse Engineering)
**Architecture**: ARM64 ELF
**Flag**: `HTB{c1nd3r_3ng1n3_unw0und}`

---

## Overview

The binary implements a custom virtual machine whose bytecode validates a 32-byte input. The validation algorithm is an eight-round substitution-permutation network (SPN): an initial key XOR followed by repeated S-box substitution, linear mixing, and round-key XOR.

The important observation is that every operation is invertible. Rather than brute-forcing 32 bytes or symbolically executing the entire VM, we can extract the constants and reverse the network directly.

## VM Structure

The VM interpreter is located at `FUN_00100880`. Its embedded ROM begins at `DAT_00100e80` and is `0x131e` bytes long.

Disassembling the bytecode reveals the following validation topology:

```text
state = input XOR K0

for round = 1..8:
    state = SBOX(state)
    state = M(state)
    state = state XOR K[round]

success if state == target
```

The round counter starts at one and exits when it reaches nine, proving that there are exactly eight rounds. This detail matters: an earlier model used nine rounds and applied keys in the wrong position.

## Extracted Components

The required data is stored in the VM ROM:

| Component | ROM offset | Size |
|-----------|------------|------|
| S-box | `0x10c4` | 256 bytes |
| Keys `K0..K8` | `0x11c4` | 9 x 32 bytes |
| Target state | `0x12e4` | 32 bytes |
| Output mask | `0x1304` | 26 bytes |

The S-box contains all 256 byte values exactly once, so an inverse S-box can be constructed directly.

The linear layer operates on the 32-byte state through XOR relationships. Symbolically tracing the bytecode from VM PC `0x0070` through `0x1070` yields a 32-by-32 binary matrix. Gaussian elimination over GF(2) confirms that this matrix is invertible and produces `M^-1`.

## Reversing the SPN

Starting with the target state, each round is undone in reverse order:

```python
for round in range(8, 0, -1):
    state = xor(state, keys[round])
    state = inverse_mix(state)
    state = bytes(inv_sbox[b] for b in state)

input_bytes = xor(state, keys[0])
```

This recovers the required 32-byte VM input:

```text
83efaaac9b9a46fbfe0cb665e082127080782320d51c1d134f5bcd157abaf50f
```

The solver then runs the complete forward network on this value. Its output matches the ROM target byte-for-byte, independently confirming the inversion.

## Flag Recovery

On success, the VM XORs the first 26 input bytes with the output mask at ROM offset `0x1304`:

```python
flag = bytes(input_bytes[i] ^ output_mask[i] for i in range(26))
```

Result:

```text
HTB{c1nd3r_3ng1n3_unw0und}
```

## Solver

The complete extraction, GF(2) inversion, reverse transformation, and forward verification are implemented in:

```text
artifacts/solve_cinder_correct_spn.py
```

The key lesson is to establish the exact round topology before implementing an inverse. Here the correct order is `input XOR K0`, then eight rounds of `SBOX -> M -> XOR Kk`.
