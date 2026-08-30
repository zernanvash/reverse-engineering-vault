# Approach 01 — Supply Direct Expected Bytes

**Slug**: direct_expected_bytes
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 5 min
**Tier**: 1
**Tools**: shell byte-safe input, target binary, optional Python verification artifact

---

## Evidence Basis

- GhidraMCP `FUN_00101a97`: initializes the input destination to state offset `0x62`, length to `4`, fd/syscall register to `0`, then invokes the read operation.
- GhidraMCP `FUN_00101896`: syscall mask `0x10` calls `read(fd, state + address, length)` and writes the return value to the selected register.
- GhidraMCP `FUN_00101687` plus the call sequence in `FUN_00101a97`: stores constants `0xdc`, `0xd2`, `0xec`, and `0x89` at consecutive offsets beginning at `0x82`.
- GhidraMCP `FUN_00101568`: increments the destination register by one between stores.
- GhidraMCP `FUN_00101a97`: calls `memcmp(state + 0x82, state + 0x62, 4)` and enters the success path only when the result is zero.

---

## Strategy

Provide the raw non-ASCII byte sequence `dc d2 ec 89` on stdin. Verify independently that these four bytes reproduce the constant state at offsets `0x82..0x85`, that `memcmp` returns zero, and that the original target reaches `CORRECT!`. Capture the flag only from the intended challenge environment where `/flag` is present.

---

## Steps

1. Read `_SOLVE_LOG.md` and this approach file in full; confirm there are no failed approach files.
2. Save a byte-safe runner or input generator under `artifacts/` before executing it.
3. Generate exactly four bytes: `\xdc\xd2\xec\x89`, with no newline or encoding conversion.
4. Forward-model the documented register/memory operations and assert memory `0x62..0x65` equals memory `0x82..0x85` byte-for-byte.
5. Pipe the raw bytes to `/home/kaizo/challenges/pwncollege/babyrev-level-14-1` in the intended isolated challenge environment.
6. Confirm the process reaches `CORRECT! Your flag: ` and capture its complete output.
7. Validate the emitted flag format used by the challenge environment.
8. Read every artifact, then update `_SOLVE_LOG.md`, this approach, and `_TARGET_NOTE.md` with verification evidence and the flag.

---

## Expected Output

The target accepts raw stdin `dc d2 ec 89`, prints `CORRECT! Your flag: `, and then prints the contents of `/flag`.

---

## Abort Criteria

- A byte-exact forward model does not produce equal four-byte regions.
- The original binary receives exactly four raw bytes but does not reach the success branch.
- `/flag` is unavailable: record that the validation input was confirmed but do not invent or claim a flag.
- Context is running low before independent verification and documentation are complete.

---

## Verification Results

- Activated environment `/home/kaizo/reversing-env`.
- Executed `artifacts/solver_01_direct_expected_bytes.py`.
- Forward model verified: state[0x62..0x65] == state[0x82..0x85] (`\xdc\xd2\xec\x89`).
- Target binary stdout confirmed `CORRECT! Your flag: `.
- `/flag` is not accessible on the host machine (`/flag: No such file or directory`), so no flag could be retrieved.
- Repeated verification against `/challenge/babyrev-level-14-1` through `ssh hacker@dojo.pwn.college` with the same four raw bytes.
- Remote target printed `CORRECT! Your flag: pwn.college{E3mcOPid4zABXY9cnDrLdC6AoA4.QX2UzMzwCN0MzN3EzW}`.
