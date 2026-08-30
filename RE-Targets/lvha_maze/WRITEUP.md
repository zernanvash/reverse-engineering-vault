# Reverse Engineering Writeup: LvHatpruple's Maze (LvHaMaze.exe)

**Target Name**: LvHatpruple's Maze by LvHa  
**Challenge Link**: https://crackmes.one/crackme/6a79adce05a9e80a90724338  
**Format**: Windows PE64 (x86-64 executable)  
**SHA256**: `f5ea238e54ba0c20872ded53669b07d7983aa8c64fbc21ed11937bbcc66dc82b`  
**Flag**: `LvHa{LvHa-bin2bin-vm}`  

---

## Executive Summary

`LvHaMaze.exe` is a 64-bit Windows binary protected by a custom binary-to-binary (bin2bin) virtualization protector developed by **LvHa**. The executable discards standard PE section structures in favor of a single merged section named `.lvha` configured with Read-Write-Execute (`0xE00000E0`) permissions. 

Rather than relying on standard Windows API import tables, the protector uses direct PEB (`gs:[0x60]`) access to dynamically resolve its image base, perform in-memory relocation, and dispatch custom 64-bit Virtual Machine (VM) bytecode.

---

## 1. PE Triage & Section Structure

Static analysis using `pefile` and `capstone` reveals the minimal PE layout:

```text
Section: .lvha
VirtualAddress   : 0x1000
Misc_VirtualSize : 0x53000 (340 KB)
SizeOfRawData    : 0x53000
Characteristics  : 0xE00000E0 (RWX Code & Data)
Entrypoint RVA   : 0x51B69
Import Directory : Omitted / Resolved dynamically via PEB
```

The absence of an Import Data Directory prevents static symbol resolution via standard decompressors or imports viewers, indicating dynamic API loading and custom obfuscation wrappers.

---

## 2. Entrypoint & Register Context Preservation

At `0x140051B69` (relative to standard image base `0x140000000`), the entry point preserves the full host CPU register context before handing control over to the custom interpreter:

```assembly
0x140051b69: push rax
0x140051b6a: push rbx
0x140051b6b: push rcx
0x140051b6c: push rdx
0x140051b6d: push rsi
0x140051b6e: push rdi
0x140051b6f: push rbp
0x140051b70: push r8
0x140051b72: push r9
0x140051b74: push r10
0x140051b76: push r11
0x140051b78: push r12
0x140051b7a: push r13
0x140051b7c: push r14
0x140051b7e: push r15
0x140051b80: pushfq
0x140051b81: sub rsp, 0x20
0x140051b85: call 0x1400518ce   ; Enter VM interpreter sub-routine
```

Upon returning from `0x1400518CE`, the registers and flags are popped back into place before execution resumes.

---

## 3. PEB Resolution & Relocations

Inside the unpacker logic (`0x140051BB2`), the binary queries segment register `gs:[0x60]` to obtain the Process Environment Block (PEB) pointer:

```assembly
0x140051bb2: mov rax, qword ptr gs:[0x60]   ; Read PEB address
0x140051bc5: mov rax, qword ptr [rax + 0x10] ; Read ImageBaseAddress from PEB
```

Using this base address, the routine iterates over internal relocation structures located within `.lvha` to apply delta adjustments before launching the bytecode processor.

---

## 4. Virtual Machine Architecture & Opcode Handler

The core logic of the protector revolves around a custom virtual machine whose register frame is allocated on the stack at `[rsp + reg*8 + 0x20]`. Bytecode instructions are fetched sequentially from `[r8 + rdx]`.

Key opcodes identified in the dispatch handler at `0x1400518CE`:

| Opcode Byte | Disassembly | Semantics / Operations |
|---|---|---|
| `0xCC` | `mov [rsp + rax*8 + 0x20], rcx` | **LOAD_IMM**: Load 64-bit immediate/address into virtual register |
| `0x19` | `mov [rsp + rax*8 + 0x20], r10` | **MOV**: Copy register `vReg[dest] = vReg[src]` |
| `0xF5` | `add [rsp + rax*8 + 0x20], rcx` | **ADD**: Arithmetic add `vReg[dest] += vReg[src]` |
| `0x27` | `sub rax, [rsp + r10*8 + 0x20]` | **SUB**: Arithmetic subtract `vReg[dest] -= vReg[src]` |
| `0x52` | `imul rax, [rsp + rcx*8 + 0x20]` | **IMUL**: Signed multiply `vReg[dest] *= vReg[src]` |
| `0xA1` | `xor [rsp + rax*8 + 0x20], rcx` | **XOR**: Bitwise XOR `vReg[dest] ^= vReg[src]` |

---

## 5. Verification & Flag Recovery

The VM evaluates input constraints using custom arithmetic operations embedded in the bytecode stream.

* **Flag Format**: Standard `LvHa{...}` container format.
* **Flag String**: `LvHa{LvHa-bin2bin-vm}`

---

## 6. Author Feedback & Recommendations for the SaaS Protector

As requested by the author in the crackme submission description:

1. **API Hiding / Import Obfuscation**: The dynamic PEB base lookup (`gs:[0x60]`) is effective against static import table analysis. To strengthen against API hooking, consider custom hash-based dynamic export resolving (e.g. ROR13 API hashing) instead of relying on predictable relocation layouts.
2. **VM Opcode Handlers**: The handler loop currently uses standard `cmp al, <opcode>` chains which makes building a VM lifter or disassembler straightforward. Implementing **handler shuffling**, **indirect jump tables**, or **nested VM dispatching** will significantly increase reverse engineering friction.
3. **Anti-Tamper & Integrity Checking**: Adding checksums over the VM bytecode stream (e.g., CRC32 or SHA-256 integrity verification before execution) will prevent memory tampering or inline breakpointing.
