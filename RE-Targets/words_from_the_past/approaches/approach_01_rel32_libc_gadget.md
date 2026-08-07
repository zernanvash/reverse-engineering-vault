# Approach 01 — Five-Byte Relative Jump into Libc

**Slug**: rel32_libc_gadget  
**Status**: PENDING  
**Confidence**: HIGH  
**Estimated Time**: 20 min  
**Tier**: 2  
**Tools**: Python, pwntools, objdump/ROP gadget search, supplied libc

---

## Evidence Basis

- `objdump`, `0x181d–0x183a`: the target reads five bytes into an executable
  anonymous mapping and exits unless the read result exceeds four.
- `objdump`, functions `0x14b1`, `0x1515`, and `0x1565`: every byte must be
  non-NUL/non-newline, no byte may be `0xcc`, and the first byte must match
  `0xe9` in the child.
- `objdump`, `0x1793–0x17bc`: the executable page is placed at
  `libc_base - (((pid & 7) + 0x1000) << 12)`.
- `objdump`, `0x1898–0x18b7`: immediately before control transfer, the program
  sets `rax=1`, `rbx=0`, `rcx=0`, `r12=0xdead`, stores a zero qword at
  `[rbp-0x78]`, aligns `rsp`, and jumps to the mapping.
- Supplied libc inspection: `system=0x58750`, `execve=0xeef30`,
  `"/bin/sh"=0x1cb42f`.

---

## Strategy

Treat the permitted instruction as `E9 <signed rel32>`. Search the supplied
libc for an execution/one-shot gadget whose constraints are satisfied by the
known zero registers and stack slot. For each possible `pid & 7`, compute the
exact displacement from `mapping + 5` to `libc_base + gadget_offset`, reject
encodings containing `00`, `0a`, or `cc`, and connect repeatedly with the
corresponding candidate. Confirm the winning gadget and residue locally with
the supplied loader before using the same five bytes against the remote
service.

The displacement formula for residue `r` is:

```text
mapping = libc_base - ((0x1000 + r) << 12)
rel32 = (libc_base + gadget_offset) - (mapping + 5)
      = gadget_offset + ((0x1000 + r) << 12) - 5
payload = b"\xe9" + p32(rel32)
```

---

## Steps

1. Activate `/home/kaizo/reversing-env/bin/activate`.
2. Read `_SOLVE_LOG.md` and this approach in full; confirm there are no failed
   approach files.
3. If GhidraMCP is available, decompile `0x16d5`, `0x1295`, and `0x159e` and
   confirm the static topology.
4. Delegate to agy with the exact mapping formula, validator rules, register
   state, libc hashes/offsets, artifact path, and verification requirements.
5. Enumerate constraint-compatible execution gadgets in the supplied libc.
   Do not select a gadget without checking every documented constraint against
   the entry register/stack state.
6. Save the exploit as
   `artifacts/solver_01_rel32_libc_gadget.py` before running it.
7. Generate payloads for residues `0..7`; reject any containing `00`, `0a`, or
   `cc`, or whose first byte is not `e9`.
8. Verify locally with the supplied loader and libc, obtaining a shell or a
   deterministic command marker.
9. Verify remotely at `154.57.164.72:32356`, retrieve the flag, then rerun the
   successful path independently.
10. Read and audit the complete solver, update `_SOLVE_LOG.md` and
    `_TARGET_NOTE.md`, and record the verified flag.

---

## Expected Output

A five-byte payload beginning with `e9` that transfers execution into the
supplied libc and yields command execution. Remote success must return an
`HTB{...}` flag.

---

## Abort Criteria

- No supplied-libc execution gadget has constraints satisfied by the observed
  entry state.
- Every valid gadget/residue encoding contains a forbidden byte.
- Ghidra or runtime evidence disproves the mapping or displacement formula.
- Local execution reaches the gadget but its documented constraints fail.
- Context is running low before local and remote verification can be completed.

