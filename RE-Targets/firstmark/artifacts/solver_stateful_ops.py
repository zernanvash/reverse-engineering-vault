#!/usr/bin/env python3
import sys
from z3 import *

# Target key tables
key1 = [3, 7, 1, 5, 2, 6, 4, 0,  3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3,  5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59, 
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]

a0_in_c = [0xb4, 0xcf, 0x4e, 0xef, 0xcb, 0x76, 0x4e, 0xe1, 
            0x80, 0x06, 0x29, 0x15, 0x44, 0x6a, 0xd3, 0xfc]

def rol(x, n, bits=32):
    n = n % bits
    return BitVecVal(((x << n) | (x >> (bits - n))) & 0xffffffff, bits)

def test_model(model_name, model_num):
    print(f"\n==========================================")
    print(f"Testing Model {model_num}: {model_name}")
    print(f"==========================================")
    
    s = Solver()
    
    # 16 input flag bytes (unknown, bounded to 0-255 or printable ASCII if desired)
    flag = [BitVec(f"flag_{i}", 32) for i in range(16)]
    for i in range(16):
        s.add(flag[i] >= 0, flag[i] <= 255)
        # Note: rs1 for OP_A is flag[i], but context note says rs1 = input byte.
        # Let's check both: input byte = flag[i], or rs1 = flag[i].
    
    S = BitVecVal(0xa5, 32)
    C = BitVecVal(0, 32)
    
    op_b_results = []
    op_c_results = []
    
    for i in range(16):
        k1 = key1[i] & 7
        k2 = key2[i]
        k3 = key3[i]
        
        inp = flag[i]
        
        if model_num == 1:
            # Model 1:
            # OP_A: res = rs1 ^ S ^ C; C_next = rs1 & S; S_next = res
            # OP_B: res = rs1 ^ S ^ C ^ rs2; C_next = rs1 & S; S_next = res
            
            # OP_A call
            rs1_a = inp
            rs2_a = k1
            res_a = rs1_a ^ S ^ C
            C_next_a = rs1_a & S
            S_next_a = res_a
            
            S = S_next_a
            C = C_next_a
            
            # OP_B call
            rs1_b = res_a
            rs2_b = k2
            res_b = rs1_b ^ S ^ C ^ rs2_b
            C_next_b = rs1_b & S
            S_next_b = res_b
            
            S = S_next_b
            C = C_next_b

        elif model_num == 2:
            # Model 2: Rotate-based
            # OP_A: result = ROL(rs1 ^ rs2 ^ S, 3); S_next = result; C unchanged
            # OP_B: result = ROL(rs1 ^ rs2 ^ S, 5); S_next = result; C unchanged
            rs1_a = inp
            rs2_a = k1
            res_a = RotateLeft(rs1_a ^ rs2_a ^ S, 3)
            S = res_a
            
            rs1_b = res_a
            rs2_b = k2
            res_b = RotateLeft(rs1_b ^ rs2_b ^ S, 5)
            S = res_b

        elif model_num == 3:
            # Model 3: Multiplication-based
            # All ops: result = (rs1 + rs2 + S) * 0x9e3779b9; S_next = result
            rs1_a = inp
            rs2_a = k1
            res_a = (rs1_a + rs2_a + S) * 0x9e3779b9
            S = res_a
            
            rs1_b = res_a
            rs2_b = k2
            res_b = (rs1_b + rs2_b + S) * 0x9e3779b9
            S = res_b

        elif model_num == 4:
            # Model 4: Same recurrence as OP_C but with rs2 XORed into the output
            # OP_A: result = rs1 ^ rs2 ^ S ^ C; C_next = rs1 & S; S_next = result
            # OP_B: result = rs1 ^ rs2 ^ S ^ C; C_next = rs1 & S; S_next = result
            rs1_a = inp
            rs2_a = k1
            res_a = rs1_a ^ rs2_a ^ S ^ C
            C_next_a = rs1_a & S
            S_next_a = res_a
            
            S = S_next_a
            C = C_next_a
            
            rs1_b = res_a
            rs2_b = k2
            res_b = rs1_b ^ rs2_b ^ S ^ C
            C_next_b = rs1_b & S
            S_next_b = res_b
            
            S = S_next_b
            C = C_next_b
            
        op_b_results.append(res_b)
        
        # OP_C call (known verified model)
        # out = a0 ^ state ^ carry
        # carry_next = a0 & old_state
        # state_next = out
        rs1_c = res_b
        rs2_c = S # wait, OP_C uses rs1=res_b, rs2=chain state a2 in code.
        # Inside custom core state machine:
        res_c = rs1_c ^ S ^ C
        C_next_c = rs1_c & S
        S_next_c = res_c
        
        S = S_next_c
        C = C_next_c
        
        op_c_results.append(res_c)
        
        # Enforce OP_B output == a0_in_c[i] (bottom 8 bits) AND OP_C result == key3[i]
        s.add((res_b & 0xff) == a0_in_c[i])
        s.add((res_c & 0xff) == k3)

    res = s.check()
    print(f"Result: {res}")
    if res == sat:
        m = s.model()
        flag_bytes = bytes([m[flag[i]].as_long() & 0xff for i in range(16)])
        print(f"SATISFIABLE!")
        print(f"Found Flag Bytes: {flag_bytes}")
        print(f"Found Flag Hex: {flag_bytes.hex()}")
        print(f"Found Flag Repr: {repr(flag_bytes)}")
        return True, flag_bytes
    else:
        print("UNSAT")
        return False, None

def main():
    output_file = "/home/kaizo/reverse-engineering-vault/RE-Targets/firstmark/artifacts/solver_stateful_output.txt"
    
    with open(output_file, "w") as out_f:
        class Tee:
            def __init__(self, *files):
                self.files = files
            def write(self, obj):
                for f in self.files:
                    f.write(obj)
                    f.flush()
            def flush(self):
                for f in self.files:
                    if not f.closed:
                        f.flush()

        old_stdout = sys.stdout
        sys.stdout = Tee(old_stdout, out_f)
        
        models = [
            ("Same core, different constants", 1),
            ("Rotate-based", 2),
            ("Multiplication-based", 3),
            ("Recurrence with rs2 XORed", 4)
        ]
        
        found = False
        for name, num in models:
            success, flag_bytes = test_model(name, num)
            if success:
                found = True
                print(f"\nSuccess with Model {num} ({name})!")
                break
                
        if not found:
            print("\nAll tested models (1-4) were UNSATISFIABLE.")

        sys.stdout = old_stdout

if __name__ == "__main__":
    main()
