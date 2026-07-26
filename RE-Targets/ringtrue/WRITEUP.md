# Ringtrue — Beginner's Writeup

**Challenge**: Cyber Apocalypse CTF 2026 (Reverse Engineering)
**Flag**: `HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}`

---

## What Does the Binary Do?

When you run `ringtrue`, it prints a fancy sci-fi boot screen and asks you for **eight numbers** (called "tones"):

```
  attune> 1 2 3 4 5 6 7 8
```

If you guess wrong, it shows a comparison of your tones vs the expected "echo" and lets you try again. If you guess right, it prints **"IT RINGS TRUE"** and reveals a secret flag.

The problem is: there are **billions of possible combinations** (each number can be any 32-bit integer). You can't guess.

---

## The Secret Inside: A Tiny Neural Network

The binary contains a **small neural network** — also called an **MLP** (Multi-Layer Perceptron). Think of it as a simple brain with three layers of 8 neurons each:

```
Input (8 numbers) → Layer 0 (8 neurons) → Layer 1 (8 neurons) → Layer 2 (8 neurons) → Output (8 numbers)
```

Each neuron does a simple math calculation:
1. Multiply each input by a **weight**
2. Add everything up plus a **bias**
3. Apply a small tweak called **Leaky ReLU**: if the result is negative, double it; if positive, leave it alone

The network was **pre-trained** with a specific set of weights and biases stored inside the binary. The expected output (called `ECHO_S`) is also stored inside.

So the challenge is: **find 8 numbers that, when run through this neural network, produce exactly the stored output**.

---

## How We Found the Answer

### Step 1: Read the Binary's Secrets

We used tools like `objdump` and `pwntools` to look inside the binary without running it. We found:

- **Weights** — 8×8 = 64 small numbers per layer (stored as `int8`, values like 5, 13, -15...)
- **Biases** — 8 numbers per layer (stored as `int32`, values like 541, -548...)
- **Target output** (`ECHO_S`) — 8 numbers: `[1542223, 574187, -2694563, -3518303, 383776, 576877, 2637871, -2518822]`
- A **ciphertext** (`VOW_CIPHER`) — 30 bytes that hide the flag

### Step 2: Let Z3 Do the Math

We wrote a Python script using **Z3**, which is a tool that solves math constraints. We told Z3:

> "Find 8 numbers X1…X8 such that running them through the neural network produces exactly ECHO_S."

Z3 treats this like a puzzle. It doesn't guess randomly — it uses smart logic to narrow down the possibilities. In **0.4 seconds**, it found the answer:

```
83  97  108  116  67  114  119  110
```

### Step 3: Unlock the Flag

When you enter the right tones, the binary doesn't just say "correct" — it also **decrypts the flag**. Here's how:

1. Take the **low byte** of each of your 8 numbers: `83, 97, 108, 116, 67, 114, 119, 110`
2. These 8 bytes spell **"SaltCrwn"** in ASCII (letters `S`, `a`, `l`, `t`, `C`, `r`, `w`, `n`)
3. Run them through **SHA-256** (a hash function) to get 32 random-looking bytes
4. **XOR** the first 30 hash bytes with the 30-byte ciphertext (`VOW_CIPHER`) stored in the binary

XOR is a simple operation: for each byte position, `flag_byte = cipher_byte XOR hash_byte`. This reveals the flag.

### Step 4: Verify

Run the binary with the winning tones:

```bash
echo "83 97 108 116 67 114 119 110" | ./ringtrue
```

Output includes:

```
IT RINGS TRUE
vault-seal: OPEN
HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}
```

---

## Key Concepts Explained

### What is a Neural Network (MLP)?
A series of "layers" where each layer does: `output = bias + sum(input[i] × weight[i])`. Then a non-linear tweak (leaky ReLU) is applied. Multiple layers stacked together can learn complex patterns.

### What is Z3?
A **constraint solver** from Microsoft Research. You give it variables and rules, and it finds values that satisfy all rules. We told it: "find 8 numbers where the network output equals exactly this target."

### What is SHA-256?
A **hash function** that turns any data into a fixed-size fingerprint (32 bytes). You can't reverse it, but you can use it as a key to scramble/unscramble secrets.

### What is XOR?
A bitwise operation: `A XOR B XOR B = A`. If you XOR ciphertext with the right key, you get the original message. The binary uses SHA-256 of the correct input as the XOR key.

---

## Tools Used

| Tool | What it did |
|------|-------------|
| `file` | Identified binary as ELF 64-bit |
| `strings` | Found messages, variable names |
| `objdump` | Disassembled the code to understand logic |
| `pwntools` | Read data sections (weights, biases, ciphertext) |
| `Z3` | Solved the MLP constraint problem |
| `hashlib` | Computed SHA-256 to decrypt the flag |

---

## The One-Liner Solution

```python
# Z3 finds: inputs [83,97,108,116,67,114,119,110]
# SHA-256 XOR VOW_CIPHER = HTB{h3y_s1gn3t_1_4m_y0ur_k1ng}
```
