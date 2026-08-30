---
target: vm.html
sha256: 7fdd942d0aeece84911a01a3ca1f78d3400a8cc0090b5c9189d5a556bb29542c
format: HTML/CSS Intel 8086 Memory
arch: x86
bits: 16
endian: little
entry: 0x0100
stripped: true
protections:
  pie: false
  nx: false
  canary: false
  relro: none
entropy_status: normal
logic_type: mixed
confidence: high
status: solved
flag: "gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}"
---

# vm_css

## Analysis Log

### 2026-08-15 — Initial Triage

Evidence:
- `file`: `/home/kaizo/gaslight/rev/handout/vm.html` is a 764.6 KiB UTF-8 HTML document.
- SHA-256: `7fdd942d0aeece84911a01a3ca1f78d3400a8cc0090b5c9189d5a556bb29542c`.
- Embedded documentation: the page is a CSS-only Intel 8086 emulator; programs load at address `0x0100`.
- CSS registration: `--IP` has initial value `256` (`0x0100`), and memory cells are encoded as `@property --mN` integer initial values.
- Extracted initial memory: prompt text begins at `0x02ea`, success text at `0x0301`, a flag-shaped printable sequence at `0x0313`, and failure text at `0x032e`.

Decision:
- entropy_status: normal; the embedded memory is directly encoded as decimal byte values.
- logic_type: mixed (8086 validation logic plus hardcoded output data).
- tools: regex-based static extraction and 16-bit x86 disassembly.
- block: none.
- confidence: high.

### 2026-08-15 — Approach 01 Failed & Correction

Evidence:
- Re-inspection of success block disassembly (`0x026e - 0x02af`):
  * `0x029c`: Pushes `0x02e5` (`!!_`) and calls writer `*0x033e`.
  * `0x02a4`: Pushes buffer address `BP-0x0a` (validated user input) and calls writer `*0x033c`.
  * `0x02ac`: Pushes `}` and calls putchar `*0x0340`.
- Retracted hardcoded candidate `gaslightCTF{ch3ck_0ut_lyra-horse}` as incomplete.
- Output topology is `gaslightCTF{ch3ck_0ut_lyra-horse!!_<validated_input>}`.
- Status set to unsolved. Requires solving input validation constraints (`0x0125 - 0x026c`).

### 2026-08-15 — Approach 02 Planned

Evidence:
- Validator bytes and disassembly are saved in `artifacts/memory.bin` and `artifacts/disassembly.txt`.
- The eight dynamic bytes occupy `BP-0x0a` through `BP-0x03`; checks use 8-bit bitwise expressions and concrete constants.

Decision:
- Use an exact Z3 `BitVec(8)` model with no unsupported character bounds.
- Require model enumeration and an independent concrete forward checker before accepting a flag.

Next action:
- Delegate Approach 02 implementation to `gemini-3.7-flash-high` and independently rerun its artifacts.

### 2026-08-15 — Approach 02 Solved & Verified

Evidence:
- Formulated an exact 8-bit BitVec model in Z3 for `[BP-0x0a]..[BP-0x03]` across all 22 branch conditions in `0x0168 - 0x026c`.
- Model enumeration in `artifacts/solver_02_z3_input_constraints.py` yielded exactly 1 unique satisfying solution: `0x32 0x51 0x59 0x39 0x30 0x48 0x36 0x46` (ASCII: `2QY90H6F`).
- Concrete forward checker independently verified all 22 comparisons in original 8086 execution order with zero mismatches.
- Success printing sequence (`0x026e - 0x02af`) concatenates:
  `congrats!\n` + `gaslight` + `CTF{ch3c` + `k_0ut_ly` + `ra-horse` + `!!_` + `2QY90H6F` + `}`.
- Final flag verified: `gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}`.
- Recorded full verification transcript in `artifacts/verification_02.txt`.
