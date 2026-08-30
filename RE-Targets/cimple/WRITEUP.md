# Writeup — cimple

**Target**: `CimpleManaged_ac9bc4e10212783b.exe`  
**Category**: Reverse Engineering  
**Flag**: `kaspersky{1s_c1mpl3_s1mple_3n0ugh_1ab7d0159a87f}`  

---

## Challenge Summary

`cimple` is a 64-bit Windows PE challenge combining:
1. A .NET managed wrapper / interpreter (`CimpleManaged.dll`).
2. An embedded resource containing custom VM bytecode (`r1KV8L4Y8H`).
3. An embedded .NET extension assembly registering extended opcodes (`4etw99fg5I` / `CimpleExtension.dll`).
4. An embedded native DLL (`BfyPYgNCok` / `CimpleNative_decompressed_sec1.bin`) loaded via in-memory PE loader (`MemoryModule`).

---

## VM Architecture & Logic

- The VM reads a 48-character user input and processes it in 16 3-byte (24-bit) blocks.
- Each block is transformed through an 8-round iterative loop consisting of:
  - Bit rotations (`rol`, `ror`)
  - Arithmetic operations and constant mixing
  - Native function invocations (`______1n`, `______i5`, `_____th3`, `____d4rk`, `____fl4g`, `____th3_`, `__h1dden`)
- Each block's computed 32-bit output is compared against a hardcoded target array stored at memory offset `86016`.

---

## Key Breakthroughs

1. **Native Export Slot Resolution**:
   The native functions are dynamically resolved through an 8-slot function table in memory (`1024 + 9 * index`). Testing function permutations identified the valid mapping:
   - Slot 0 (1024): `______1n`
   - Slot 1 (1033): `______i5`
   - Slot 2 (1042): `_____th3`
   - Slot 3 (1051): `____d4rk`
   - Slot 4 (1060): `____fl4g`
   - Slot 5 (1069): `____th3_`
   - Slot 6 (1078): `__h1dden`

2. **Bytecode Initialization State**:
   Traced execution from address 0x0 to 0x76a to capture the exact initialized memory image (`vm_init_memory.bin`), establishing `mem[1536] = 0x019d7b31`, `mem[1552] = 0x9cbc386c`, and `mem[1568] = 0xa73d50a8`.

3. **C JIT Solver**:
   Constructed `fast_solver.c` to directly invoke the native routines via `mmap` under the MS x64 ABI. Brute-forcing each 24-bit block against its corresponding target recovered all 16 chunks in under a second.

---

## Recovered Blocks

| Block | Hex Value | Characters | Target Value |
|---|---|---|---|
| 0 | `0x73616b` | `kas` | `0x264d7b93` |
| 1 | `0x726570` | `per` | `0x5cf34fbc` |
| 2 | `0x796b73` | `sky` | `0x49b2f699` |
| 3 | `0x73317b` | `{1s` | `0x21842f55` |
| 4 | `0x31635f` | `_c1` | `0x1e90355e` |
| 5 | `0x6c706d` | `mpl` | `0x7e173ee8` |
| 6 | `0x735f33` | `3_s` | `0x2655c670` |
| 7 | `0x706d31` | `1mp` | `0x88d8ca77` |
| 8 | `0x5f656c` | `le_` | `0x36bb5bce` |
| 9 | `0x306e33` | `3n0` | `0xa3fc037d` |
| 10 | `0x686775` | `ugh` | `0x2779a2d3` |
| 11 | `0x61315f` | `_1a` | `0xa9939a8a` |
| 12 | `0x643762` | `b7d` | `0x9521f3a0` |
| 13 | `0x353130` | `015` | `0xb39edbc9` |
| 14 | `0x386139` | `9a8` | `0x2fa250ee` |
| 15 | `0x7d6637` | `7f}` | `0xfaea1ff2` |

**Flag**: `kaspersky{1s_c1mpl3_s1mple_3n0ugh_1ab7d0159a87f}`
