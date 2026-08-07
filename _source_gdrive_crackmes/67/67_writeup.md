# Writeup: 67_loc_crackme.exe

**Challenge**: 67_loc_crackme.exe — "My first ever crackme!"
**Author**: unknown
**Password**: `iamasillykitten`
**Status**: Solved

---

## 1. Initial Triage

```
$ file 67_loc_crackme.exe
PE32 executable for MS Windows 6.00 (console), Intel i386, 6 sections

$ sha256sum 67_loc_crackme.exe
684f10e5e5280a4515bdd4518f446312cacd6209c36da0bdead315058561f51a
```

Entry at `0x0042ba08`. Stripped. 696 functions — a strong indicator of LLVM control-flow flattening.

### Key Strings

```
Enter password:
12!(@*#(ami*1^@*
nice drs bro
nice peb flag bro
nice veh debugger bro
nice debug port bro
Scylla hide is long detected bro
can you just not write to peb?
Did you really try to spoof Heavens gate?
You know no one likes RWX regions right?
```

The binary has **8 anti-debug checks** — PEB, VEH, debug port, DR registers, ScyllaHide, Heaven's Gate, VirtualQuery, and NtGlobalFlag.

---

## 2. Obfuscation Structure

The binary uses LLVM **control-flow flattening** with a dispatcher at `0x4154f0`. Each basic block calls this dispatcher with a state ID and jumps to the returned address:

```asm
push <state_id>
call 0x4154f0    ; dispatcher returns next block address
add esp, 4
jmp eax
```

**Opaque predicate pattern** (dead code):

```asm
clc               ; clear carry
jae +1            ; always taken (carry is clear)
dead_call junk    ; never executes
```

1320 dispatcher calls across 696 functions.

---

## 3. Anti-Debug Bypass (or lack thereof)

Under WINE, every attempt crashes identically:

```
0024:err:seh:NtRaiseException Unhandled exception code c0000005 flags 0 addr 0x40e107
```

The anti-debug checks detect WINE's emulated ntdll and corrupt execution state before the password comparison runs. No WINE bypass was attempted since the challenge can be solved entirely statically.

---

## 4. Static Analysis — Extracting the Validation Logic

Despite the CF flattening, the real instructions in each basic block are straightforward. Filtering out the opaque predicates and dispatcher transitions reveals a clean pattern.

### Data Constants

**Expected string** at VA `0x44122f` (16 bytes):

```
Index: 0  1  2  3  4  5  6  7  8  9  10 11 12 13 14 15
Hex:   31 32 21 28 40 2a 23 28 61 6d 69 2a 31 5e 40 2a
Char:  1  2  !  (  @  *  #  (  a  m  i  *  1  ^  @  *
```

**Blob** at VA `0x441241` (16 bytes):

```
Index: 0   1   2   3   4   5   6   7   8   9   10  11  12  13  14  15
Hex:   85  35  c4  94  33  34  f4  44  81  60  00  e5  54  b3  e2  a2
```

### Comparison Pattern

Each of the 14 (or 16) comparison points follows the same structure:

```asm
movzcl byte [ebp-XX], ecx    ; load reference byte (expected[i] or blob[i])
xor   cl, byte [ebp-YY]      ; xor with input byte
mov   eax, ecx
sar   al, 4                  ; arithmetic shift right 4
shl   cl, 4                  ; shift left 4
or    cl, al                 ; nibble swap: (x << 4) | (x >> 4) [sar variant]
cmp   cl, byte [ebp-ZZ]      ; compare against expected result
sete  byte [ebp-WW]          ; store 1 if equal
```

All 14 sete results are ANDed together at `0x41515f-0x415186`:
```asm
and bl, [ebp-0x48]      ; flag 1
and bl, [ebp-0x30]      ; flag 2
...
and bl, bh              ; flag 14
```

If the AND result is non-zero → success.

### The Core Formula

The validation reduces to:

```
nibble_swap(input[i] ^ reference[i]) == target[i]
```

Where `nibble_swap(x) = ((x << 4) | (x >> 4)) & 0xFF`.

For all 16 positions, the reference bytes are the **expected string** and the target bytes are the **blob**. The formula is self-inverting:

```
input[i] = expected[i] ^ nibble_swap(blob[i])
```

---

## 5. Computing the Password

Using Python:

```python
expected = bytes([0x31, 0x32, 0x21, 0x28, 0x40, 0x2a, 0x23, 0x28,
                  0x61, 0x6d, 0x69, 0x2a, 0x31, 0x5e, 0x40, 0x2a])
blob = bytes([0x85, 0x35, 0xc4, 0x94, 0x33, 0x34, 0xf4, 0x44,
              0x81, 0x60, 0x00, 0xe5, 0x54, 0xb3, 0xe2, 0xa2])

def nibble_swap(x):
    return ((x << 4) | (x >> 4)) & 0xFF

password = bytes([expected[i] ^ nibble_swap(blob[i]) for i in range(16)])
print(password)  # b'iamasillykitten\x00'
```

Full verification:

```
input[ 0] = 0x69 (i), nibble_swap ^ exp = 0x85, blob[0] = 0x85 ✓
input[ 1] = 0x61 (a), nibble_swap ^ exp = 0x35, blob[1] = 0x35 ✓
input[ 2] = 0x6d (m), nibble_swap ^ exp = 0xc4, blob[2] = 0xc4 ✓
input[ 3] = 0x61 (a), nibble_swap ^ exp = 0x94, blob[3] = 0x94 ✓
input[ 4] = 0x73 (s), nibble_swap ^ exp = 0x33, blob[4] = 0x33 ✓
input[ 5] = 0x69 (i), nibble_swap ^ exp = 0x34, blob[5] = 0x34 ✓
input[ 6] = 0x6c (l), nibble_swap ^ exp = 0xf4, blob[6] = 0xf4 ✓
input[ 7] = 0x6c (l), nibble_swap ^ exp = 0x44, blob[7] = 0x44 ✓
input[ 8] = 0x79 (y), nibble_swap ^ exp = 0x81, blob[8] = 0x81 ✓
input[ 9] = 0x6b (k), nibble_swap ^ exp = 0x60, blob[9] = 0x60 ✓
input[10] = 0x69 (i), nibble_swap ^ exp = 0x00, blob[10] = 0x00 ✓
input[11] = 0x74 (t), nibble_swap ^ exp = 0xe5, blob[11] = 0xe5 ✓
input[12] = 0x74 (t), nibble_swap ^ exp = 0x54, blob[12] = 0x54 ✓
input[13] = 0x65 (e), nibble_swap ^ exp = 0xb3, blob[13] = 0xb3 ✓
input[14] = 0x6e (n), nibble_swap ^ exp = 0xe2, blob[14] = 0xe2 ✓
input[15] = 0x00 ( ), nibble_swap ^ exp = 0xa2, blob[15] = 0xa2 ✓
```

---

## 6. Password

```
iamasillykitten
```

16 bytes: 15 printable ASCII characters + null terminator.

---

## 7. Lessons Learned

1. **LLVM CF flattening can be defeated by filtering opaque predicates.** Each basic block's real instructions are simple when separated from the dispatcher transitions.
2. **Anti-debug checks don't prevent static analysis.** The binary crashes under WINE but the validation logic is trivially extracted from the decompiled code.
3. **Nibble-swap is its own inverse.** This made password recovery straightforward: `password[i] = expected[i] ^ nibble_swap(blob[i])`.
4. **"Main is 67 lines of code"** — the core password check really is just a 16-byte loop with a nibble-swap XOR comparison. The remaining lines are anti-debug and obfuscation infrastructure.

---

## 8. Artifacts

All analysis files are in `RE-Targets/67_loc_crackme/`:

| File | Description |
|------|-------------|
| `_SOLVE_LOG.md` | Master progress log |
| `_TARGET_NOTE.md` | Target metadata and analysis history |
| `_WRITEUP.md` | This writeup |
| `approaches/approach_01_direct_password_FAILED.md` | Failed WINE attempt |
| `approaches/approach_02_z3_constraints.md` | Successful static approach |
| `artifacts/z3_solver.py` | Z3 constraint solver (initial attempt) |
| `artifacts/z3_solver2.py` | Refined solver with nibble_swap |
| `artifacts/verify_password.py` | Password verification script |
| `artifacts/extract_comparisons.py` | Comparison extraction tool |
| `artifacts/extract_bh.py` | BH register value tracer |
