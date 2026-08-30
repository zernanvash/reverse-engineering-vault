# pekaboo — Writeup & Beginner Walkthrough

**Challenge**: pekaboo  
**Category**: Reverse Engineering (Crackme / CTF)  
**Platform / Architecture**: Linux x86-64 ELF (PIE, Stripped)  
**Difficulty**: Medium / Advanced (Custom Bytecode VM + Anti-Analysis + $\text{GF}(2)$ Systems)  
**Flag**: `Thryve{Th3_Bl00d_1s_bl2ck}`  

---

## 1. Executive Summary

`pekaboo` presents a ritual: 13 cryptic questions presented sequentially across 13 stages. Each stage expects an exact 13-character answer. 

Under the hood, the binary:
1. Executes three pre-`main` constructor routines (`_INIT_0`, `_INIT_1`, `_INIT_2`) to initialize global state seeds.
2. Runs anti-debugging and anti-analysis checks (inspecting `/proc/self/status`, `sys_openat`, parent process names, and debugger environment variables).
3. Interprets a **custom bytecode virtual machine (VM)** for each of the 13 rounds to validate the 104 bits ($13 \text{ bytes} \times 8 \text{ bits}$) of input per round.
4. Uses the VM instructions to generate a **linear system of equations over $\text{GF}(2)$** (binary parity checks) for each round.
5. Feeds the concatenation of all 13 valid inputs into a cryptographic decryptor (`FUN_001045a0`) to print the ASCII art banner and flag.

The punchline of the challenge is thematic: the program states *"Every answer is wrong. The ritual is invariant."* Solving the linear equations for all 13 stages reveals that every single stage requires the exact same 13-byte input: **`give me blood`**.

---

## 2. Beginner's Mental Model: How to Approach This Challenge

If you are a beginner looking at a binary like this, you might feel overwhelmed by:
- 13 rounds of inputs.
- Mysterious assembly / long decompilation.
- Complex hashing constants (`-0x40a7b892e31b1a47`, `-0x6b2fb644ecceee15`).
- Anti-debug checks that crash or alter execution in GDB.

Here is the systematic, tool-driven methodology to conquer such challenges without manual guesswork:

```mermaid
flowchart TD
    A[1. Triage & Recon] -->|Strings, checksec, file| B[2. Decompile main in Ghidra]
    B -->|Identify 13-round loop| C[3. Isolate the Core Validator FUN_00103bf0]
    C -->|Identify Custom Bytecode VM| D[4. Recognize GF-2 Parity Pattern]
    D -->|Opcode 0x07, 0x19, 0x6e| E[5. Automate with Python & Z3 / Gaussian Elimination]
    E -->|Solve all 13 stages| F[6. Pipe 'give me blood' x 13 -> Flag!]
```

---

## 3. Step-by-Step Walkthrough

### Step 1: Initial Reconnaissance & Triage

First, run standard Linux reconnaissance tools to understand what you're dealing with:

```bash
$ file pekaboo
pekaboo: ELF 64-bit LSB pie executable, x86-64, version 1 (SYSV), dynamically linked, stripped

$ checksec --file=pekaboo
    Arch:     amd64-64-little
    RELRO:    Partial RELRO
    Stack:    No canary found
    NX:       NX enabled
    PIE:      PIE enabled

$ strings -n 8 pekaboo
/proc/self/status
TracerPid:
/proc/%ld/comm
VALGRIND_OPTS
LD_PRELOAD
LD_AUDIT
QEMU_LD_PREFIX
DYNAMORIO_OPTIONS
```

**Key Takeaways for Beginners**:
- The binary is **stripped** (no function names or variable symbols in the binary).
- Strings reveal anti-debugging strings checking for tracers, emulators, and preload hooks.

---

### Step 2: Static Analysis in Ghidra (`main` at `0x00102310`)

When loading the stripped binary into Ghidra:
1. Navigate to the `entry` function (`0x00103290`).
2. Notice the call `__libc_start_main(&LAB_00102310, ...)` — this identifies `0x00102310` as `main`.
3. In Ghidra, press `F` at `0x00102310` to create a function and rename it to `main`.

#### Decompiled `main` Logic:

```c
// 1. Prints ritual banner
puts("[ pekaboo ]");
puts("Every answer is wrong. The ritual is invariant.\n");

// 2. Loop 13 rounds (uVar11 = 0..12)
do {
    // Prints question prompt e.g. [01/13] ...
    printf("[%02u/%02u] %s\n> ", uVar11 + 1, 13, prompt);
    
    // Reads input line
    fgets(input_buf, 0x100, stdin);
    if (strcspn(input_buf, "\r\n") != 0xd) { // Length MUST be 13 chars!
        fail();
    }
    
    // Anti-debug checks set uVar6 = 0 if running normally, non-zero if debugged
    
    // Calls round validator FUN_00103bf0
    FUN_00103bf0(&status, uVar11, input_buf, state, uVar6);
    if (status != 0) {
        fail(); // Bad input!
    }
    
    // Store 13 bytes into buffer and update state
    uVar11++;
} while (uVar11 != 13);

// 3. Decrypt and print flag!
FUN_001045a0(all_169_bytes, state);
```

**What we learn**:
- Each round requires an input of **exactly 13 bytes**.
- `FUN_00103bf0` is the single function responsible for validating the 13 bytes.
- Passing all 13 rounds calls `FUN_001045a0` which decrypts and prints the flag.

---

### Step 3: Inspecting Constructor Initializations (`.init_array`)

Before `main` executes, ELF constructor functions run. Checking cross-references to global variable `DAT_00114018` reveals:
- `_INIT_0`: Mutates `DAT_00114018` and `DAT_00114010`.
- `_INIT_1`: Rotates and XORs `DAT_00114018`.
- `_INIT_2`: Applies SplitMix64 hash round and updates `DAT_00114018`.

In Python, we can simulate these 3 one-liners accurately:
```python
# Initial values from binary data section:
DAT_14018 = 0xf20b2237ab368ed6
DAT_14010 = 0x8de697ad09cd28a5

# _INIT_0:
DAT_14018 = u64(rol64(DAT_14018 ^ 0xf071dd5262dca406, 0x11) + 0x2bdf4d1ae947bb7c)
DAT_14010 = u64(DAT_14010 ^ mix64(DAT_14018))

# _INIT_1:
DAT_14018 = u64(rol64(DAT_14018 + 0xa450ffb79267f445, 0x1d) ^ 0xcda2cc6ad9b3512a)
DAT_14010 = u64(rol64(DAT_14018, 7) + DAT_14010)

# _INIT_2:
DAT_14018 = u64(mix64(DAT_14018 ^ 0x339d7d9bd931bad2) + 0x8ab94c26a88c6e2b)
DAT_14010 = u64(ror64(DAT_14018, 0x17) ^ DAT_14010)
```

---

### Step 4: Decompiling the Custom Bytecode VM (`FUN_00103bf0`)

`FUN_00103bf0` is an opcode dispatcher that iterates over encrypted 64-bit bytecode instructions stored in `DAT_00106810`.

#### Instruction Decryption:
Each instruction is decrypted via SplitMix64 keystream:
$$\text{insn} = \text{raw\_qword} \oplus \text{SplitMix64}((pc + 1) \cdot K_1 \oplus \text{round\_key} \oplus K_2)$$

#### Opcode Breakdown:

| Opcode | Operation | Functionality |
|---|---|---|
| `0x07` | Setup Masks | Generates a 64-bit mask `local_d8` and a 40-bit mask `local_e0` (total 104-bit mask). |
| `0x19` | Parity Check | Computes $\text{parity}(\text{input}[0..7] \land \text{mask}_{64}) \oplus \text{parity}(\text{input}[8..12] \land \text{mask}_{40})$. |
| `0x6e` | Target Compare | Extracts target expected bit $b_{\text{expected}}$ from data section `DAT_00106760` and XORs into condition flag $u_{10} = \text{parity} \oplus b_{\text{expected}}$. |
| `0x33` | Check Accumulation | `local_f8 |= u_10`. If $u_{10} = 1$ (parity mismatch), error flag `local_f8` becomes non-zero! |
| `0x01, 0x29, 0x40` | Register Mix | State rotation and register diffusion. |
| `0xdf` | Jump | Relative branch offset. |
| `0x55` | Exit VM | Terminates VM execution and checks `local_f8 == 0`. |

#### The Realization:
Each test in the VM is simply:
$$\bigoplus_{i=0}^{103} (\text{mask}_i \cdot \text{input\_bit}_i) = b_{\text{expected}} \pmod 2$$

For each 13-byte input (104 bits), the VM executes **exactly 104 parity checks**. This is a **$104 \times 104$ linear system of equations over the finite field $\text{GF}(2)$**!

---

### Step 5: Automated Tool-Driven Solution (Python + $\text{GF}(2)$ Gaussian Elimination)

Rather than manually tracing equations, we write a Python script to:
1. Decrypt the bytecode for each round.
2. Collect the 104 linear equation masks and target bits.
3. Solve the $104 \times 104$ matrix over $\text{GF}(2)$ using standard Gaussian elimination.
4. Update the chaining state for the next round.

```python
# Gaussian elimination over GF(2)
for col in range(104):
    pivot = next(r for r in range(col, 104) if A[r][col] == 1)
    A[col], A[pivot] = A[pivot], A[col]
    b[col], b[pivot] = b[pivot], b[col]
    for r in range(104):
        if r != col and A[r][col] == 1:
            for c in range(col, 104):
                A[r][c] ^= A[col][c]
            b[r] ^= b[col]

# b is now the exact 104-bit solution for the round
ans_bytes = int("".join(str(x) for x in reversed(b)), 2).to_bytes(13, "little")
```

Running this solver across all 13 rounds yields:
```text
Round 00: b'give me blood'
Round 01: b'give me blood'
Round 02: b'give me blood'
...
Round 12: b'give me blood'
```

---

### Step 6: Flag Execution & Verification

Feeding $13 \times \texttt{"give me blood\\n"}$ into the binary:

```bash
$ python3 -c "print(('give me blood\n' * 13), end='')" | ./pekaboo
```

```text
[ pekaboo ]
Every answer is wrong. The ritual is invariant.

[01/13] What is the ABI of a nightmare?
> [02/13] What is the ABI of a nightmare?
> [03/13] Which page permission tastes like rust?
> [04/13] What password does entropy forget?
> [05/13] How many teeth does a shadow have?
> [06/13] Which byte comes after the end of memory?
> [07/13] Which stack frame belongs to tomorrow?
> [08/13] Which relocation points toward the wound?
> [09/13] How many names can one stripped symbol forget?
> [10/13] Which register remembers your first lie?
> [11/13] How many bits fit inside a drop of rain?
> [12/13] What is the return address of a ghost?
> [13/13] What does zero divide when no one watches?
>  _____ _   _ _____ 
|_   _| | | | ____|
  | | | |_| |  _|  
  | | |  _  | |___ 
  |_| |_| |_|_____|

Thryve{Th3_Bl00d_1s_bl2ck}
```

---

## 4. Beginner Cheat Sheet: Recognizing $\text{GF}(2)$ Systems in Binaries

When analyzing a reverse engineering challenge, look for these telltale signs of $\text{GF}(2)$ systems:

1. **Parity Lookup Tables**: Look for constants like `0x6996` (which represents the 16-entry 4-bit parity table: binary `0110 1001 1001 0110`), or `__builtin_parity` / `POPCNT` instructions.
2. **Bitwise AND followed by XOR Folding**:
   ```c
   x ^= x >> 32;
   x ^= x >> 16;
   x ^= x >> 8;
   x ^= x >> 4;
   parity = (0x6996 >> (x & 0xf)) & 1;
   ```
3. **Number of Checks Equals Bit Length**: If an $N$-bit input is subjected to $N$ independent parity checks, it is almost certainly a linear system over $\text{GF}(2)$ solvable in $O(N^3)$ milliseconds.
