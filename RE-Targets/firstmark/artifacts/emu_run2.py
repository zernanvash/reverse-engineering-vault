#!/usr/bin/env python3
"""Run validate function directly with custom ops."""
import sys
sys.path.insert(0, '/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts')
from emu_firstmark import *

path = '/home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf'
entry, segments, elf_data = load_elf(path)

# Helper: set up emu and run validate, capture 16 OP_C outputs as OP_D is called
def run_validate(op_a, op_b, op_c, input_byte=0):
    emu = RV32Emu(segments, elf_data, entry)
    emu.regs[REGS_SP] = 0x80100000
    emu.regs[REGS_RA] = 0
    emu.custom_op_a = op_a
    emu.custom_op_b = op_b
    emu.custom_op_c = op_c
    
    outputs = []
    def op_d(rs1, rs2):
        outputs.append(rs1 & 0xff)
    emu.custom_op_d = op_d
    emu.max_inst = 10000
    
    # Set up validate function call: a0 = BSS pointer
    emu.regs[REGS_A0] = 0x80000000
    # Write input byte to BSS[0]
    emu.write_byte(0x80000000, input_byte)
    
    # Run validate
    try:
        emu.run(0x200000d0, 0x20000178)
    except Exception as e:
        pass  # expected for various reasons
    
    return outputs[:16]  # first 16 outputs

# Test cinderbound XOR chain
print("=== Cinderbound XOR on firstmark ===")
def op_a_xor(rs1, rs2): return rs1 ^ (rs2 & 0xff)
def op_b_xor(rs1, rs2): return rs1 ^ rs2
def op_c_xor(rs1, rs2): return rs1 ^ rs2

out = run_validate(op_a_xor, op_b_xor, op_c_xor)
print(f"  output: {[hex(b) for b in out]}")
print(f"  ascii:  {repr(bytes(out))}")
print(f"  key3:   {[hex(b) for b in [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59,0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]]}")

# Test: what if OP_C is identity and only chain propagates?
print("\n=== OP_C = chain-only ===")
def op_a_id(rs1, rs2): return rs1
def op_b_id(rs1, rs2): return rs1
def op_c_chain(rs1, rs2): return rs2  # just the chain

out = run_validate(op_a_id, op_b_id, op_c_chain)
print(f"  output: {[hex(b) for b in out]}")

# Test: what if all ops are ADD?
print("\n=== All ADD ===")
def op_a_add(rs1, rs2): return (rs1 + (rs2 & 7)) & 0xffffffff
def op_b_add(rs1, rs2): return (rs1 + rs2) & 0xffffffff
def op_c_add(rs1, rs2): return (rs1 + rs2) & 0xffffffff

out = run_validate(op_a_add, op_b_add, op_c_add)
print(f"  output: {[hex(b) for b in out]}")

# Test: all SUB
print("\n=== All SUB ===")
def op_a_sub(rs1, rs2): return (rs1 - (rs2 & 7)) & 0xffffffff
def op_b_sub(rs1, rs2): return (rs1 - rs2) & 0xffffffff
def op_c_sub(rs1, rs2): return (rs1 - rs2) & 0xffffffff

out = run_validate(op_a_sub, op_b_sub, op_c_sub)
print(f"  output: {[hex(b) for b in out]}")

# Test: OP_A lookup table (8 constant values for selectors 0..7), 
# OP_B XOR, OP_C XOR
print("\n=== OP_A = LUT, OP_B = XOR, OP_C = XOR ===")
LUT = [0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF, 0x11, 0x22]
def op_a_lut(rs1, rs2): return LUT[rs2 & 7]

out = run_validate(op_a_lut, op_b_xor, op_c_xor)
print(f"  output: {[hex(b) for b in out]}")

# Test: OP_A XOR key2[i], OP_C = chain XOR weird pattern
print("\n=== Weird: OP_A = xor k1, OP_B = add k2, OP_C = xor chain ===")
def op_a_xorsel(rs1, rs2): return rs1 ^ (1 << (rs2 & 7))
def op_b_add(rs1, rs2): return (rs1 + rs2) & 0xffffffff

out = run_validate(op_a_xorsel, op_b_add, op_c_xor)
print(f"  output: {[hex(b) for b in out]}")

# Key insight: test what OP_A produces for each selector (0..7) with input 0
print("\n=== OP_A constants per selector (input=0) ===")
for sel in range(8):
    emu = RV32Emu(segments, elf_data, entry)
    emu.regs[REGS_SP] = 0x80100000
    emu.regs[REGS_RA] = 0
    emu.custom_op_a = lambda rs1, rs2: rs1  # identity (returns input=0)
    emu.custom_op_b = lambda rs1, rs2: rs1
    emu.custom_op_c = lambda rs1, rs2: rs1
    
    # Test: simulate a single iteration with known op results
    # Key: what values of A (OP_A result for each selector) make the pipeline work?
    pass

# Try: what if we choose OP_A result for each selector to make the first 8 match?
# Then propagate chain and check if last 8 match too.
print("\n=== Constraint solving: find A values per selector ===")
key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59, 0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]
chain_init = 0xa5

# For each OP_A selector (0..7), we need one 32-bit constant A_sel
# Chain at iteration i depends on all previous iterations
# If OP_B = XOR with key2[i] and OP_C = XOR with chain:
# result[i] = input XOR A[k1[i]] XOR key2[i] XOR chain[i]
# chain[i+1] = result[i]
# With input=0:
# result[0] = A[3] XOR 3 XOR 0xa5
# chain[1] = result[0]
# result[1] = A[7] XOR 2 XOR result[0]
# ...

# For OP_B=XOR, OP_C=XOR, we have:
# chain[i+1] = result[i] = A[k1[i]] XOR key2[i] XOR chain[i]
# This is a recurrence.
# Let's solve: given result[i] & 0xff must match key3[i],
# we need A[k1[i]] such that A[k1[i]] & 0xff = key3[i] XOR key2[i] XOR chain[i]

print("\nSolving with OP_B=XOR, OP_C=XOR:")
A = [None] * 8  # 32-bit constants for selectors 0..7
chain = chain_init
possible = True
for i in range(16):
    sel = key1[i]
    k2 = key2[i]
    k3 = key3[i]
    needed_low = k3 ^ k2 ^ (chain & 0xff)
    
    if A[sel] is None:
        A[sel] = needed_low  # set low byte, upper bits unknown
        print(f"  iter {i}: sel={sel}, A[sel] & 0xff = 0x{needed_low:02x}")
    else:
        if (A[sel] & 0xff) != needed_low:
            print(f"  CONFLICT at iter {i}: sel={sel}, need 0x{needed_low:02x}, have 0x{A[sel] & 0xff:02x}")
            possible = False
            break
    
    # compute result[i] = A[sel] XOR k2 XOR chain
    # We only need low byte for comparison, but chain propagates full 32-bit result
    # If we only set A[sel]'s low byte, upper bytes of result are unknown
    # But they affect future chains through carries...
    # With XOR, upper bytes of result = A[sel].upper XOR 0 XOR chain.upper
    # Since XOR has no carry, the low byte doesn't affect upper bytes
    chain = (A[sel] ^ k2 ^ chain) & 0xffffffff
    
if possible:
    print(f"\n  Possible A values (low byte only):")
    for sel in range(8):
        print(f"    sel {sel}: 0x{A[sel]:02x} (low byte)")
    print(f"  Full recurrence solved! No contradictions.")
else:
    print(f"\n  XOR/XOR model has conflicts even with just low bytes")

# Try OP_B=ADD, OP_C=XOR
print("\n\nSolving with OP_B=ADD, OP_C=XOR:")
A = [None] * 8
chain = chain_init
possible = True
for i in range(16):
    sel = key1[i]
    k2 = key2[i]
    k3 = key3[i]
    # result[i] = (A[sel] + k2) XOR chain[i]
    # result[i] & 0xff = k3
    # (A_low + k2) & 0xff XOR chain_low = k3
    # A_low = (k3 XOR chain_low - k2) & 0xff
    needed_low = ((k3 ^ (chain & 0xff)) - k2) & 0xff
    
    if A[sel] is None:
        A[sel] = needed_low
        print(f"  iter {i}: sel={sel}, A[sel] & 0xff = 0x{needed_low:02x}")
    else:
        if (A[sel] & 0xff) != needed_low:
            print(f"  CONFLICT at iter {i}: sel={sel}, need 0x{needed_low:02x}, have 0x{A[sel] & 0xff:02x}")
            possible = False
            break
    
    # result = A + k2 XOR chain (full 32-bit)
    # Carry from low byte addition can affect upper bytes!
    result = (A[sel] + k2) ^ chain
    chain = result & 0xffffffff
    
if possible:
    print(f"  ADD/XOR model works for low byte. But carry from addition may cause chain issues.")
    print(f"  Need to verify with full 32-bit computation...")
    # Re-verify: compute result_low for each iteration
    chain = chain_init
    for i in range(16):
        sel = key1[i]
        k2 = key2[i]
        k3 = key3[i]
        result_low = ((A[sel] + k2) ^ chain) & 0xff
        match = "✓" if result_low == k3 else "✗"
        print(f"    iter {i}: result_low=0x{result_low:02x} expected=0x{k3:02x} {match}")
        result = (A[sel] + k2) ^ chain
        chain = result & 0xffffffff

# Try OP_B=SUB, OP_C=XOR
print("\n\nSolving with OP_B=SUB, OP_C=XOR:")
A = [None] * 8
chain = chain_init
possible = True
for i in range(16):
    sel = key1[i]
    k2 = key2[i]
    k3 = key3[i]
    # result[i] = (A[sel] - k2) XOR chain[i]
    # A_low = (k3 XOR chain_low + k2) & 0xff
    needed_low = ((k3 ^ (chain & 0xff)) + k2) & 0xff
    
    if A[sel] is None:
        A[sel] = needed_low
        print(f"  iter {i}: sel={sel}, A[sel] & 0xff = 0x{needed_low:02x}")
    else:
        if (A[sel] & 0xff) != needed_low:
            print(f"  CONFLICT at iter {i}: sel={sel}, need 0x{needed_low:02x}, have 0x{A[sel] & 0xff:02x}")
            possible = False
            break
    
    result = (A[sel] - k2) ^ chain
    chain = result & 0xffffffff

if possible:
    chain = chain_init
    for i in range(16):
        sel = key1[i]
        k2 = key2[i]
        k3 = key3[i]
        result_low = ((A[sel] - k2) ^ chain) & 0xff
        match = "✓" if result_low == k3 else "✗"
        print(f"    iter {i}: result_low=0x{result_low:02x} expected=0x{k3:02x} {match}")
        result = (A[sel] - k2) ^ chain
        chain = result & 0xffffffff
