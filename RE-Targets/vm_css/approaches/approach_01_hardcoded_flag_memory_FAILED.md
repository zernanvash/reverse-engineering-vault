# Approach 01 — Hardcoded Flag in Emulated Memory (FAILED)

**Slug**: hardcoded_flag_memory
**Status**: FAILED
**Failure Type**: Incomplete Candidate / Constraint Solving Required
**Target File**: `vm.html` (`memory.bin`)

---

## Command Output Log & Evidence

- Extracted `@property --mN` memory values into `artifacts/memory.bin`.
- Memory string buffers found at:
  - `0x030a`: `'gaslight'`
  - `0x0313`: `'CTF{ch3c'`
  - `0x031c`: `'k_0ut_ly'`
  - `0x0325`: `'ra-horse'`
  - `0x02e5`: `21 21 5f 00` (`'!!_'`)
- Success branch instruction trace (0x026e - 0x02af):
  ```text
  0x026e: push 0x0301 ('congrats') -> call *0x033c
  0x0274: push 0x02e0 ('\n') -> call *0x033e
  0x027c: push 0x030a ('gaslight') -> call *0x033c
  0x0284: push 0x0313 ('CTF{ch3c') -> call *0x33c
  0x028c: push 0x031c ('k_0ut_ly') -> call *0x33c
  0x0294: push 0x0325 ('ra-horse') -> call *0x33c
  0x029c: push 0x02e5 ('!!_') -> call *0x033e (4-byte writer prints '!!_' + '\n')
  0x02a4: lea -0xa(%bp), %ax -> push %ax -> call *0x033c (8-byte writer prints validated input)
  0x02ac: push $0x7d ('}') -> call *0x0340 (putchar)
  ```

---

## Why It Failed

1. The initial candidate `gaslightCTF{ch3ck_0ut_lyra-horse}` was incomplete because it omitted the `!!_` string loaded from `0x02e5` at `0x029c` and printed by `*0x033e`.
2. Furthermore, at `0x02a4`, the success path loads the address of the validated user input buffer at `BP-0x0a` and passes it to the string writer `*0x033c`.
3. The true success output topology is: `gaslightCTF{ch3ck_0ut_lyra-horse!!_<validated_input>}`.
4. Because `<validated_input>` is governed by constraint checks in `0x0125 - 0x026c`, the flag cannot be read directly from hardcoded memory cells. The hardcoded flag memory approach is disproven.

---

## What Not To Repeat

- **Do NOT assume memory string fragments form the complete flag.** Always trace every write call in the success sequence to account for dynamic buffer printing.
- **Do NOT bypass input validation constraints.** Static extraction of static strings is insufficient when dynamic input is included inside the flag boundaries.

---

## Key Intelligence for Next Approach

- The flag prefix up to the dynamic input is: `gaslightCTF{ch3ck_0ut_lyra-horse!!_`.
- The missing component is the 8-byte (or 8-character) validated input stored at stack buffer `BP-0x0a` (specifically indices `BP-0x0a` through `BP-0x03`).
- To solve the remaining flag suffix, an approach must solve the 8086 input validation logic between `0x0125` and `0x026c` using Z3 symbolic execution or manual constraint solving.

