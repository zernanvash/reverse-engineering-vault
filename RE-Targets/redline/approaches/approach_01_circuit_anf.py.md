# Approach 01 — Circuit Algebraic Normal Form (ANF) Modeling & GF(2) Elimination

**Slug**: circuit_anf
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, GF(2) Gaussian Elimination, CryptoMiniSat, Z3

---

## Evidence Basis

- Decompiled `main` (`0x00401780`) parses 36 input bytes (`0x24`), expands them into 288 initial wire bits, and executes 2,972 gate operations from a structured dispatch table at `0x4a14a0` to `0x4ace60`.
- Gate functions implement basic Boolean logic: `NOT` (`0x401bb0`), `XOR` (`0x401bd0`), `NAND` (`0x401c00`), `SPLIT` (`0x401c30`), and random mask.
- 320 output wires are checked at `0x47ec00` against constant expected bit vector at `0x47ef20`.
- Algebraic modeling over $\text{GF}(2)$ shows each output bit is an ANF polynomial of degree $\le 2$ involving at most one quadratic monomial pair $(x_u \land x_v)$.

---

## Strategy

1. Extract the 2,972 gate operations and 320 target bit assertions directly from binary bytes.
2. Symbolically evaluate the circuit in $\text{GF}(2)$ using polynomial sets (tracking XOR sum of terms and constant bit).
3. Formulate the combined system of 320 circuit equations + 36 ASCII bit constraints + format constraints as a linear system augmented with quadratic variables $w_k = x_{u_k} \land x_{v_k}$.
4. Perform Reduced Row Echelon Form (RREF) Gaussian elimination over $\text{GF}(2)$ to reduce the search space to 16 free variables.
5. Evaluate remaining states using CPU parity instructions to find the exact unique input string.

---

## Steps

1. Parse binary gate table and output indices using Python `struct`.
2. Symbolically propagate ANF representations through all 2,972 gates.
3. Construct matrix over $\text{GF}(2)$ for linear constraints and quadratic mappings.
4. Execute Gaussian elimination and solve for the 36-byte flag.
5. Verify recovered flag against the original binary.

---

## Expected Output

Recovered 36-byte ASCII flag that prints `consensus: ACCEPTED` when piped to `./redline`.
Result: `ThryveCTF{red_black_relays_dont_lie}`.

---

## Abort Criteria

- If circuit outputs have high polynomial degree ($> 4$) preventing algebraic reduction.
- If linear system has unsatisfiable contradictions under valid format constraints.
