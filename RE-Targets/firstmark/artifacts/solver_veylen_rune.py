#!/usr/bin/env python3
"""First Mark Solver: Print all 64 raw outputs for Veylen Marr's 3rd Rune stateful OP_C."""

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]

STATE_INIT = 0xa5

def op_xor(a, b): return (a ^ b) & 0xff
def op_add(a, b): return (a + b) & 0xff
def op_sub(a, b): return (a - b) & 0xff
def op_subr(a, b): return (b - a) & 0xff
def op_or(a, b): return (a | b) & 0xff
def op_and(a, b): return (a & b) & 0xff
def op_rol(a, b): return (((a << (b & 7)) | (a >> (8 - (b & 7))))) & 0xff
def op_ror(a, b): return (((a >> (b & 7)) | (a << (8 - (b & 7))))) & 0xff

OPS = [
    ("xor", op_xor),
    ("add", op_add),
    ("sub", op_sub),
    ("subr", op_subr),
    ("or", op_or),
    ("and", op_and),
    ("rol", op_rol),
    ("ror", op_ror),
]

def main():
    print("Printing all 64 flag candidates under Veylen's 3rd Rune model:")
    for op_a_name, op_a_fn in OPS:
        for op_b_name, op_b_fn in OPS:
            state = STATE_INIT
            carry = 0
            flag_bytes = []
            
            for i in range(16):
                k1 = key1[i] & 7
                k2 = key2[i]
                target = key3[i]
                
                # out = a0_b ^ state ^ carry
                out_target = target
                a0_b = (out_target ^ state ^ carry) & 0xff
                
                # Invert OP_B
                if op_b_name == "xor": a0_a = a0_b ^ k2
                elif op_b_name == "add": a0_a = (a0_b - k2) & 0xff
                elif op_b_name == "sub": a0_a = (a0_b + k2) & 0xff
                elif op_b_name == "subr": a0_a = (k2 - a0_b) & 0xff
                elif op_b_name == "rol":
                    s = k2 & 7
                    a0_a = (((a0_b >> s) | (a0_b << (8 - s)))) & 0xff if s!=0 else a0_b
                elif op_b_name == "ror":
                    s = k2 & 7
                    a0_a = (((a0_b << s) | (a0_b >> (8 - s)))) & 0xff if s!=0 else a0_b
                else: a0_a = a0_b
                
                # Invert OP_A
                if op_a_name == "xor": inp_b = a0_a ^ k1
                elif op_a_name == "add": inp_b = (a0_a - k1) & 0xff
                elif op_a_name == "sub": inp_b = (a0_a + k1) & 0xff
                elif op_a_name == "subr": inp_b = (k1 - a0_a) & 0xff
                elif op_a_name == "rol":
                    s = k1 & 7
                    inp_b = (((a0_a >> s) | (a0_a << (8 - s)))) & 0xff if s!=0 else a0_a
                elif op_a_name == "ror":
                    s = k1 & 7
                    inp_b = (((a0_a << s) | (a0_a >> (8 - s)))) & 0xff if s!=0 else a0_a
                else: inp_b = a0_a
                
                flag_bytes.append(inp_b)
                
                # Carry update: carry = old_a0 & state
                # Wait! Is old_a0 equal to a0_b or input[i] or a0_a?
                # The text says: "Each round it computes out = a0 ^ state ^ carry, then updates the hidden carry as carry = old_a0 & state."
                # In OP_C (CUSTOM-1 f3=0 f7=0 rs1=a0, rs2=a2), rs1 IS a0_b (the value passed into OP_C)!
                new_carry = (a0_b & state) & 0xff
                state = out_target
                carry = new_carry
                
            res = bytes(flag_bytes)
            asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in res)
            print(f"OP_A={op_a_name:5s} OP_B={op_b_name:5s} -> {asc} | hex: {res.hex()}")

if __name__ == "__main__":
    main()
