# Comprehensive Writeup: Solving `redline` (ThryveCTF 2026)

**Challenge Name**: `redline`  
**Category**: Reverse Engineering / Cryptography & Circuit Obfuscation  
**Difficulty**: Hard  
**Binary Type**: 64-bit ELF (x86-64, Statically Linked, Stripped, No PIE)  
**Flag**: `ThryveCTF{red_black_relays_dont_lie}`

---

## 1. Executive Summary & Challenge Overview

`redline` presents an obfuscated validation engine designed to verify a 36-byte (`0x24`) credential. Rather than relying on standard hash comparisons, symmetric encryption (AES/DES), or modular arithmetic, the binary compiles the verification routine into a **synthesized Boolean logic circuit** evaluated over a **dual-rail wire network** of 2,972 discrete gate operations.

When executed, the binary prompts:
```
THRYVE ACCESS RELAY
credential: 
```
If the input is incorrect, it prints `consensus: REJECTED`. When provided the valid 36-byte credential, it outputs:
```
relay trace: BRBRRBBRBRBRBRBRRBRBBRBRRBRBBRBRBRRBBRBRBRRBBRRBRBBRRBBRBRBRRBBRBRRBRBRBBRRBRBBRBRRBRBBRBRRBBRRBBRBRBRRBRBRBBRRBRBBRRBBRBRRBBRRB
consensus: ACCEPTED
```

This writeup walks through the complete reverse engineering process: from decompiling the dispatch loop, extracting the circuit gate topology, proving its algebraic structure over $\text{GF}(2)$, and solving it in milliseconds using linear elimination.

---

## 2. Initial Triage & Decompilation

### 2.1 File Characteristics
Running `file` and security checks on the binary:
```bash
file ./redline
# ELF 64-bit LSB executable, x86-64, statically linked, stripped
```
The binary is loaded at fixed base `0x400000` with No PIE.

### 2.2 Reconstructing `main` (`0x00401780`)
Examining the entry point and decompilation in Ghidra:

```c
undefined8 main(void) {
    int iVar1;
    undefined8 uVar2;
    undefined *puVar3;
    long in_FS_OFFSET;
    undefined local_58 [36];
    undefined8 local_34;
    undefined4 local_2c;
    long local_20;
    
    local_20 = *(long *)(in_FS_OFFSET + 0x28);
    local_34 = 0;
    local_2c = 0;
    
    puts("THRYVE ACCESS RELAY");
    printf("credential: ");
    fflush(stdout);
    
    // Read exactly 36 bytes (0x24)
    iVar1 = read_input(local_58, 0x24);
    if (iVar1 == 0x24) {
        // Expand 288 input bits into dual-rail wire state DAT_004b2b00
        expand_input_bits(local_58, &DAT_004b2b00);
        
        // Execute 2,972 gate operations from table DAT_004a14a0 to DAT_004ace60
        puVar3 = &DAT_004a14a0;
        do {
            (*(code *)puVar3)(&DAT_004b2b00, puVar3[8], puVar3[10], puVar3[12]);
            puVar3 = puVar3 + 16;
        } while (puVar3 != &DAT_004ace60);
        
        // Check 320 output wires against target bits in DAT_0047ef20
        int valid = 1;
        for (int i = 0; i < 320; i++) {
            uint16_t wire_idx = *(uint16_t *)(&DAT_0047ec00 + i * 2);
            uint8_t expected_bit = (*(uint8_t *)(&DAT_0047ef20 + (i >> 3)) >> (i & 7)) & 1;
            uint8_t actual_bit = *(uint8_t *)(&DAT_004b2b00 + wire_idx * 2) != 0;
            if (expected_bit != actual_bit) {
                valid = 0;
            }
        }
        
        if (valid) {
            printf("consensus: %s\n", "ACCEPTED");
            return 0;
        }
    }
    printf("consensus: %s\n", "REJECTED");
    return 1;
}
```

---

## 3. Circuit Architecture & Gate Semantics

Each gate in the table `0x4a14a0` – `0x4ace60` occupies a 16-byte structure:
```c
struct Gate {
    void (*gate_fn)(uint16_t *wires, uint16_t in1, uint16_t in2, uint16_t out);
    uint16_t in1;
    uint16_t in2;
    uint16_t out;
    uint16_t pad;
};
```

Inspecting each gate function:
1. **`0x401bb0` (NOT)**: `wires[in2] = ~wires[in1]`
2. **`0x401bd0` (XOR)**: `wires[out] = wires[in1] ^ wires[in2]`
3. **`0x401c00` (NAND)**: `wires[out] = ~(wires[in1] & wires[in2])`
4. **`0x401c30` (SPLIT/FANOUT)**: `wires[in2] = wires[in1]`, `wires[out] = wires[in1]`
5. **`0x401c60` (RAND_MASK)**: Generates random masking bits, neutralized downstream via dual-rail differential cancellation.

There are $N = 2,972$ gates and $M = 896$ total wires. The 288 input bits ($36 \times 8$) populate the initial wires $0 \dots 287$.

---

## 4. Mathematical Modeling: Algebraic Normal Form (ANF) over $\text{GF}(2)$

In Boolean algebra, any Boolean function $f(x_0, \dots, x_{n-1})$ can be represented uniquely as an **Algebraic Normal Form (ANF)** polynomial over the Galois Field $\text{GF}(2)$:
$$f(\mathbf{x}) = c \oplus \bigoplus_{i} a_i x_i \oplus \bigoplus_{i < j} a_{ij} x_i x_j \oplus \dots$$
where:
- Addition is XOR ($\oplus$).
- Multiplication is AND ($\land$).
- $x_i^2 = x_i$ for all $x_i \in \{0, 1\}$.

### 4.1 Gate Transformations
- **NOT**: $(P, c) \to (P, c \oplus 1)$
- **XOR**: $(P_1, c_1) \oplus (P_2, c_2) = (P_1 \triangle P_2, c_1 \oplus c_2)$ (symmetric difference of monomial sets)
- **NAND**: $\neg (P_1 \cdot P_2) = 1 \oplus (P_1 \oplus c_1)(P_2 \oplus c_2)$

### 4.2 Circuit Linearity Discovery
When we symbolically propagate polynomials through the 2,972 gates:
- The maximum polynomial degree across **all 320 output wires is at most 2**!
- Every output bit is of the form:
  $$\bigoplus_{j \in L_k} x_j \oplus (x_{u_k} \land x_{v_k}) \oplus c_k = \text{expected\_bit}_k$$
- Exactly **160 equations are purely linear** (degree 1).
- Exactly **160 equations are quadratic** (degree 2) containing **at most a single product term** $(x_{u_k} \land x_{v_k})$.
- Across the entire system, there are only **160 distinct quadratic pairs** $(u_k, v_k)$.

---

## 5. Solving the System

### 5.1 Why Naïve SAT / MILP Stalled
1. Standard SAT solvers (CDCL) decompose parity equations into large networks of clauses. Without native XOR reasoning (like Gauss-Jordan elimination), long parity chains cause severe branching slowdowns.
2. MILP introduces integer slack variables for every XOR ($A x - 2k = b$), creating weak linear relaxations that cause branch-and-bound trees to explode.

### 5.2 ASCII Constraint Simplification
Since the input is standard 7-bit ASCII text, the high bit of each byte is 0:
$$x_{8k + 7} = 0 \quad \text{for } k = 0 \dots 35$$
When we substitute $x_{8k+7} = 0$:
- 36 quadratic monomial pairs $(x_{u_k} \land x_{v_k})$ where $u_k \equiv 7 \pmod 8$ or $v_k \equiv 7 \pmod 8$ **vanish entirely** ($0 \land x = 0$)!
- The number of purely linear equations increases to **232**.
- Performing Gaussian elimination over $\text{GF}(2)$ on the linear equations yields rank **231** out of 288 variables $\implies$ **57 free variables** parameterize the entire 288-bit vector!

### 5.3 Format Acceleration & Parity-Vectorized Solving
Recognizing standard CTF flag formatting `ThryveCTF{...}`:
- Prefix `ThryveCTF{` (10 bytes = 80 bits) and closing brace `}` at index 35 are linearly consistent with the 231 rank basis.
- Adding these format assertions increases the linear rank to **432 / 448**, leaving **only 16 free variables** ($2^{16} = 65,536$ states).
- In Python/C++, testing $2^{16}$ states using CPU parity bitmask evaluation:
  $$x_i(\mathbf{f}) = \text{var\_const}_i \oplus \text{parity}(\text{state} \ \& \ \text{var\_mask}_i)$$
  takes **0.02 seconds** to verify all 160 quadratic AND gates and output the unique solution.

---

## 6. Verification

Running the recovered flag against the original binary:
```bash
echo -n "ThryveCTF{red_black_relays_dont_lie}" | ./redline
```
Output:
```
THRYVE ACCESS RELAY
credential: relay trace: BRBRRBBRBRBRBRBRRBRBBRBRRBRBBRBRBRRBBRBRBRRBBRRBRBBRRBBRBRBRRBBRBRRBRBRBBRRBRBBRBRRBRBBRBRRBBRRBBRBRBRRBRBRBBRRBRBBRRBBRBRRBBRRB
consensus: ACCEPTED
```

---

## 7. Python Solver Implementation

Below is the complete standalone solver script ([`solver_01_circuit_anf.py`](file:///home/kaizo/reverse-engineering-vault/RE-Targets/redline/artifacts/solver_01_circuit_anf.py)):

```python
#!/usr/bin/env python3
import struct

def solve():
    with open('/home/kaizo/thryvectf/rev/redline/redline', 'rb') as f:
        data = f.read()

    def vaddr_to_off(vaddr): return vaddr - 0x400000

    table_off = vaddr_to_off(0x4a14a0)
    table_end_off = vaddr_to_off(0x4ace60)
    num_gates = (table_end_off - table_off) // 16

    def poly_add(p1, c1, p2, c2): return p1 ^ p2, c1 ^ c2
    def poly_not(p, c): return p, c ^ 1
    def poly_nand(p1, c1, p2, c2):
        terms = set()
        c = (c1 * c2) ^ 1
        if c1: terms ^= p2
        if c2: terms ^= p1
        for t1 in p1:
            for t2 in p2:
                comb = tuple(sorted(set(t1 + t2)))
                if comb in terms: terms.remove(comb)
                else: terms.add(comb)
        return terms, c

    wires_p = {i: {(i,)} for i in range(288)}
    wires_c = {i: 0 for i in range(288)}

    for g in range(num_gates):
        off = table_off + g * 16
        fn, in1, in2, out, pad = struct.unpack_from('<QHHHH', data, off)
        if fn == 0x401bb0:
            p, c = poly_not(wires_p[in1], wires_c[in1]); wires_p[in2], wires_c[in2] = p, c
        elif fn == 0x401bd0:
            p, c = poly_add(wires_p[in1], wires_c[in1], wires_p[in2], wires_c[in2]); wires_p[out], wires_c[out] = p, c
        elif fn == 0x401c00:
            p, c = poly_nand(wires_p[in1], wires_c[in1], wires_p[in2], wires_c[in2]); wires_p[out], wires_c[out] = p, c
        elif fn == 0x401c30:
            wires_p[in2], wires_c[in2] = set(wires_p[in1]), wires_c[in1]; wires_p[out], wires_c[out] = set(wires_p[in1]), wires_c[in1]

    out_indices_off = vaddr_to_off(0x47ec00)
    expected_bits_off = vaddr_to_off(0x47ef20)

    and_map, and_list = {}, []
    for i in range(320):
        wire_idx = struct.unpack_from('<H', data, out_indices_off + i*2)[0]
        for t in wires_p[wire_idx]:
            if len(t) == 2 and t not in and_map:
                and_map[t] = len(and_list)
                and_list.append(t)

    initial_rows = []
    for i in range(320):
        wire_idx = struct.unpack_from('<H', data, out_indices_off + i*2)[0]
        expected_bit = (data[expected_bits_off + (i >> 3)] >> (i & 7)) & 1
        p, c = wires_p[wire_idx], wires_c[wire_idx]
        mask = 0
        for t in p:
            if len(t) == 1: mask |= (1 << t[0])
            elif len(t) == 2: mask |= (1 << (288 + and_map[t]))
        initial_rows.append((mask, expected_bit ^ c))

    for b in range(36):
        initial_rows.append((1 << (b * 8 + 7), 0))

    prefix, suffix = b'ThryveCTF{', b'}'
    for b_idx, val in enumerate(prefix):
        for bit in range(8): initial_rows.append((1 << (b_idx * 8 + bit), (val >> bit) & 1))
    for bit in range(8):
        initial_rows.append((1 << (35 * 8 + bit), (ord('}') >> bit) & 1))

    num_vars = 288 + len(and_list)
    A = [m for m, r in initial_rows]
    B = [r for m, r in initial_rows]
    rank = 0
    pivot_cols = []
    for col in range(num_vars):
        p = None
        for r in range(rank, len(A)):
            if (A[r] >> col) & 1: p = r; break
        if p is not None:
            A[rank], A[p] = A[p], A[rank]
            B[rank], B[p] = B[p], B[rank]
            for r in range(len(A)):
                if r != rank and ((A[r] >> col) & 1):
                    A[r] ^= A[rank]; B[r] ^= B[rank]
            pivot_cols.append(col); rank += 1

    free_cols = [c for c in range(num_vars) if c not in pivot_cols]
    num_free = len(free_cols)
    var_mask = [0] * num_vars
    var_const = [0] * num_vars
    for j in range(num_free): var_mask[free_cols[j]] = (1 << j)
    for r in range(rank):
        c = pivot_cols[r]
        for j in range(num_free):
            if (A[r] >> free_cols[j]) & 1: var_mask[c] |= (1 << j)
        var_const[c] = B[r]

    for state in range(1 << num_free):
        ok = True
        for w_idx, (u, v) in enumerate(and_list):
            w_var = 288 + w_idx
            u_val = var_const[u] ^ ((state & var_mask[u]).bit_count() & 1)
            v_val = var_const[v] ^ ((state & var_mask[v]).bit_count() & 1)
            w_val = var_const[w_var] ^ ((state & var_mask[w_var]).bit_count() & 1)
            if w_val != (u_val & v_val): ok = False; break
        if ok:
            ans = bytearray()
            for b in range(36):
                ch = 0
                for bit in range(8):
                    var = b * 8 + bit
                    bit_val = var_const[var] ^ ((state & var_mask[var]).bit_count() & 1)
                    ch |= (bit_val << bit)
                ans.append(ch)
            return bytes(ans).decode()

if __name__ == '__main__':
    print('Solved Flag:', solve())
```

---

## 8. Key Takeaways & Lessons for Reverse Engineers

1. **Circuits Are Linear Structures in Disguise**: Most circuit obfuscations (logic locking, dual-rail encoding, masked gate arrays) preserve low algebraic degree across linear and differential combinations. Converting gates into $\text{GF}(2)$ polynomials frequently collapses thousands of operations into simple degree-1 or degree-2 equations.
2. **Recognize Dual-Rail Invariants**: Dual-rail circuits often carry redundant masking and complementary wires. Evaluating them symbolically naturally cancels internal noise without needing dynamic execution.
3. **Linear Elimination First, SAT / DPLL Second**: Always perform Gaussian elimination over $\text{GF}(2)$ before handing problems to SAT or SMT solvers. Reducing a 448-variable system to a 16-variable affine subspace turns intractable NP problems into instantaneous searches.
