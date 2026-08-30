# Writeup — babyrev-level-14-1

## Target Overview
- **Binary**: `/home/kaizo/challenges/pwncollege/babyrev-level-14-1`
- **SHA256**: `7803cbcf0611ffaead6444644f3309964fc4540c087750db540b49f576960114`
- **Architecture**: x86-64 PIE ELF (stripped)
- **Emulated Architecture**: Yan85 custom emulator

---

## Evidence & Analysis

1. **Input Setup**:
   - `FUN_00101a97` initializes emulated register `4` to `0x62`, register `1` to `4`, and register `2` to `0`.
   - Syscall mask `0x10` (`FUN_00101896`) translates to `read(fd=0, buffer=state+0x62, length=4)`.

2. **Expected Pattern Setup**:
   - Emulated register `4` is set to `0x82` and register `1` to `1`.
   - Constants `0xdc`, `0xd2`, `0xec`, `0x89` are stored sequentially in memory starting at `state + 0x82` via `FUN_00101687` and `FUN_00101568`.

3. **Validation & Verification**:
   - `FUN_00101a97` executes `memcmp(state + 0x82, state + 0x62, 4)`.
   - Upon zero difference, it outputs `CORRECT! Your flag: ` and reads `/flag`.

---

## Solver Usage

The Python solver artifact is located at `artifacts/solver_01_direct_expected_bytes.py`:

```bash
source /home/kaizo/reversing-env/bin/activate
python3 RE-Targets/babyrev-level-14-1/artifacts/solver_01_direct_expected_bytes.py
```

---

## Verification Results

- **Input**: Exactly 4 bytes `\xdc\xd2\xec\x89`.
- **Target Output**:
  ```text
  [+] Welcome to /home/kaizo/challenges/pwncollege/babyrev-level-14-1!
  ...
  CORRECT! Your flag:
  ```
- **Local result**: `/flag` is absent locally, but the copied binary reached its success path.
- **Remote verification command**:

  ```bash
  /usr/bin/printf '\334\322\354\211' \
    | ssh hacker@dojo.pwn.college /challenge/babyrev-level-14-1
  ```

- **Remote result**: the original challenge binary printed `CORRECT!` and returned the flag.

## Flag

```text
pwn.college{E3mcOPid4zABXY9cnDrLdC6AoA4.QX2UzMzwCN0MzN3EzW}
```
