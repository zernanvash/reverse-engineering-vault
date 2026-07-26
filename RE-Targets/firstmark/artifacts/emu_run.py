#!/usr/bin/env python3
"""Run firstmark validate function through custom emulator with various op models."""
import sys
sys.path.insert(0, '/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts')
from emu_firstmark import RV32Emu, load_elf, REGS_A0, REGS_A1, REGS_A2, REGS_A3, REGS_A4, REGS_A5, REGS_A6, REGS_A7, REGS_S0, REGS_S1, REGS_S2, REGS_S3, REGS_S4, REGS_S5, REGS_S6, REGS_S7, REGS_RA, REGS_SP, REGS_ZERO, REGS_T0, REGS_T1, REGS_T2, REGS_T3, REGS_T4, REGS_T5, REGS_T6, REG_NAMES

path = '/home/kaizo/challenges/rev/cyber-apocalypse-ctf/firstmark/first-mark.elf'
entry, segments, elf_data = load_elf(path)

key1_bytes = []
key2_bytes = []
key3_bytes = []

# Read keys
emu = RV32Emu(segments, elf_data, entry)
for i in range(16):
    key1_bytes.append(emu.read_byte(0x200001f4 + i))
    key2_bytes.append(emu.read_byte(0x20000204 + i))
    key3_bytes.append(emu.read_byte(0x20000214 + i))

print("Key data:")
print(f"  key1: {[hex(b) for b in key1_bytes]}")
print(f"  key2: {[hex(b) for b in key2_bytes]}")
print(f"  key3: {[hex(b) for b in key3_bytes]}")

# === Define operation models ===

# Cinderbound-style XOR chain (proven to work for sister challenge)
def op_a_cinderbound(rs1, rs2):
    """XOR: a0 = rs1 ^ rs2"""
    return rs1 ^ rs2

def op_b_cinderbound(rs1, rs2):
    """XOR: a0 = rs1 ^ rs2"""
    return rs1 ^ rs2

def op_c_cinderbound(rs1, rs2):
    """XOR with chain: a0 = rs1 ^ rs2 (chain)"""
    return rs1 ^ rs2

def op_d_cinderbound(rs1, rs2):
    """Output: compare with key3, or store"""
    pass

# === Test cinderbound-style XOR ===
print("\n=== Testing cinderbound-style XOR ===")
for input_val in [0, 0x20]:  # try input=0 or input=' ' (space = first char of text)
    emu = RV32Emu(segments, elf_data, entry)
    emu.regs[REGS_SP] = 0x80100000
    emu.regs[REGS_RA] = 0
    emu.custom_op_a = op_a_cinderbound
    emu.custom_op_b = op_b_cinderbound
    emu.custom_op_c = op_c_cinderbound
    emu.custom_op_d = op_d_cinderbound
    emu.max_inst = 5000
    
    # Initialize BSS with input
    emu.write_byte(0x80000000 + 0, input_val)
    
    # Run entry init
    emu.run(0x20000000, 0x20000058)
    
    # Run stone witness print and main
    emu.run(0x20000094, 0x200000d0)
    
    # Run validate
    try:
        emu.run(0x200000d0, 0x20000178)
    except Exception as e:
        pass
    
    print(f"  input[0]={input_val}: final a0=0x{emu.regs[REGS_A0]:08x} a2=0x{emu.regs[REGS_A2]:08x} s1={emu.regs[REGS_S1]}")

# === Try all standard ops systematically ===
import itertools

def make_op(name, fn):
    """Make a custom op function with a name."""
    fn.__name__ = name
    return fn

# OP_A candidates: rs1 = input byte (0), rs2 = key_sel (0..7)
# Since input=0, OP_A(0, sel) just produces a constant for each sel
# We can try: identity, XOR with sel, ADD with sel, AND, OR, etc.
op_a_funcs = {
    'id': lambda rs1, rs2: rs1,  # a0 = a0 (identity)
    'xorsel': lambda rs1, rs2: rs1 ^ (rs2 & 7),
    'addsel': lambda rs1, rs2: rs1 + (rs2 & 7),
    'mulseq': lambda rs1, rs2: (rs2 & 7) * 0x01010101,  # constant per sel
    'selconst': lambda rs1, rs2: [0x00, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77][rs2 & 7],
    'zero': lambda rs1, rs2: 0,
    'ones': lambda rs1, rs2: 0xffffffff,
    'not': lambda rs1, rs2: ~rs1 & 0xffffffff,
}

# OP_B candidates
op_b_funcs = {
    'xor': lambda rs1, rs2: rs1 ^ rs2,
    'add': lambda rs1, rs2: (rs1 + rs2) & 0xffffffff,
    'sub': lambda rs1, rs2: (rs1 - rs2) & 0xffffffff,
    'or': lambda rs1, rs2: rs1 | rs2,
    'and': lambda rs1, rs2: rs1 & rs2,
    'id': lambda rs1, rs2: rs1,
    'mul': lambda rs1, rs2: (rs1 * rs2) & 0xffffffff,
    'xornot': lambda rs1, rs2: rs1 ^ ~rs2,
    'rotl': lambda rs1, rs2: ((rs1 << (rs2 & 0x1f)) | (rs1 >> (32 - (rs2 & 0x1f)))) & 0xffffffff,
    'rotr': lambda rs1, rs2: ((rs1 >> (rs2 & 0x1f)) | (rs1 << (32 - (rs2 & 0x1f)))) & 0xffffffff,
}

# OP_C candidates (note: chain is rs2 here, and then a2 = a0 after OP_C)
op_c_funcs = {
    'xor': lambda rs1, rs2: rs1 ^ rs2,
    'add': lambda rs1, rs2: (rs1 + rs2) & 0xffffffff,
    'sub': lambda rs1, rs2: (rs1 - rs2) & 0xffffffff,
    'or': lambda rs1, rs2: rs1 | rs2,
    'and': lambda rs1, rs2: rs1 & rs2,
    'id': lambda rs1, rs2: rs1,
    'xornot': lambda rs1, rs2: rs1 ^ ~rs2,
    'mul': lambda rs1, rs2: (rs1 * rs2) & 0xffffffff,
    'addsub': lambda rs1, rs2: (rs1 + rs2 - (rs2 >> 1)) & 0xffffffff,
    'rotl': lambda rs1, rs2: ((rs1 << (rs2 & 0x1f)) | (rs1 >> (32 - (rs2 & 0x1f)))) & 0xffffffff,
    'chainonly': lambda rs1, rs2: rs2,  # ignore OP_B result, just chain
}

# Try all 16-byte outputs for each OP_A/OP_B/OP_C combo
print("\n=== Systematic search ===")
found_any = False

for oa_name, oa_fn in op_a_funcs.items():
    for ob_name, ob_fn in op_b_funcs.items():
        for oc_name, oc_fn in op_c_funcs.items():
            
            emu = RV32Emu(segments, elf_data, entry)
            emu.regs[REGS_SP] = 0x80100000
            emu.regs[REGS_RA] = 0
            emu.custom_op_a = oa_fn
            emu.custom_op_b = ob_fn
            emu.custom_op_c = oc_fn
            emu.custom_op_d = lambda rs1, rs2: None
            emu.max_inst = 5000
            
            # Run entry
            emu.run(0x20000000, 0x20000058)
            # Run main+validate
            emu.run(0x20000094, 0x20000178)
            
            result = emu.regs[REGS_A2]  # chain after all iterations
            result_bytes = [(result >> (8*i)) & 0xff for i in range(4)]
            
            # Check if any part looks like a flag
            all_printable = all(32 <= b < 127 for b in result_bytes)
            has_htb = all(b in b'HTB{' or 32 <= b < 127 for b in result_bytes)
            
            if all_printable or has_htb:
                print(f"  {oa_name}/{ob_name}/{oc_name}: chain=0x{result:08x} bytes={result_bytes} {repr(bytes(result_bytes))}")
                found_any = True

if not found_any:
    print("  No readable output found with standard ops")
    print("\nTrying to extract 16 individual OP_C outputs...")
    
    # Alternative: track all 16 OP_C outputs
    for oa_name, oa_fn in list(op_a_funcs.items())[:3]:
        for ob_name, ob_fn in list(op_b_funcs.items())[:3]:
            for oc_name, oc_fn in list(op_c_funcs.items())[:3]:
                
                outputs = []
                
                def make_op_d(outs):
                    def op_d(rs1, rs2):
                        outs.append(rs1 & 0xff)
                    return op_d
                
                emu = RV32Emu(segments, elf_data, entry)
                emu.regs[REGS_SP] = 0x80100000
                emu.regs[REGS_RA] = 0
                emu.custom_op_a = oa_fn
                emu.custom_op_b = ob_fn
                emu.custom_op_c = oc_fn
                emu.custom_op_d = make_op_d(outputs)
                emu.max_inst = 5000
                
                emu.run(0x20000000, 0x20000058)
                emu.run(0x20000094, 0x20000178)
                
                result_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in outputs[:16])
                expected_str = ''.join(chr(b) if 32 <= b < 127 else '.' for b in key3_bytes)
                
                # Check if matches key3
                matches = outputs[:16] == key3_bytes
                printable = all(32 <= b < 127 for b in outputs[:16])
                
                if matches:
                    print(f"  *** MATCH: {oa_name}/{ob_name}/{oc_name}: {bytes(outputs[:16])}")
                elif printable:
                    print(f"  PRINTABLE: {oa_name}/{ob_name}/{oc_name}: {repr(bytes(outputs[:16]))}")
                elif result_str.count('.') < 4:
                    print(f"  PARTIAL: {oa_name}/{ob_name}/{oc_name}: {result_str}")
