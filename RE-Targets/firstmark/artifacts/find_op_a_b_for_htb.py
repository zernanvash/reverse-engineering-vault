#!/usr/bin/env python3
"""Find OP_A and OP_B functions mapping HTB{ prefix through Veylen's 3rd Rune."""

key1 = [3, 7, 1, 5, 2, 6, 4, 0, 3, 7, 1, 5, 2, 6, 4, 0]
key2 = [3, 2, 3, 2, 5, 7, 2, 3, 5, 7, 2, 3, 5, 7, 2, 3]
key3 = [0x11, 0x7a, 0x35, 0x90, 0x7e, 0x88, 0xb0, 0x59,
        0x79, 0x7f, 0x56, 0x6a, 0x3a, 0x10, 0xe9, 0x05]
text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f,
        0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # " keep your steel"

PREFIX = b"HTB{"
STATE_INIT = 0xa5

def get_required_b_out():
    """Compute the exact required b_out for iterations 0..3 given PREFIX HTB{."""
    state = STATE_INIT
    carry = 0
    b_outs = []
    
    for i in range(4):
        target = key3[i]
        out_target = target
        
        # out = b_out ^ state ^ carry
        # => b_out = out_target ^ state ^ carry
        b_out = (out_target ^ state ^ carry) & 0xff
        b_outs.append(b_out)
        
        # update carry & state for next round
        new_carry = (b_out & state) & 0xff
        new_state = out_target
        state = new_state
        carry = new_carry
        
    return b_outs

def main():
    b_outs = get_required_b_out()
    print("For HTB{ prefix under Veylen's 3rd Rune:")
    for i in range(4):
        inp = PREFIX[i]
        k1 = key1[i] & 7
        k2 = key2[i]
        txt = text[i]
        req_b = b_outs[i]
        print(f"  Iter {i}: input='{chr(inp)}' (0x{inp:02x}), k1={k1}, k2={k2}, text=0x{txt:02x} -> required b_out=0x{req_b:02x}")

    print("\n--- Searching candidate OP_A / OP_B definitions ---")
    
    # Candidate OP_A operations taking (input, k1, text)
    # Candidate OP_B operations taking (a_out, k2, text)
    
    # Let's test combinations of bitwise, shift, text-XOR, arithmetic, etc.
    op_funcs = []
    
    # helper operations
    def f_xor_k(x, k, t): return x ^ k
    def f_xor_t(x, k, t): return x ^ t
    def f_xor_kt(x, k, t): return x ^ k ^ t
    def f_add_k(x, k, t): return (x + k) & 0xff
    def f_add_t(x, k, t): return (x + t) & 0xff
    def f_sub_k(x, k, t): return (x - k) & 0xff
    def f_sub_t(x, k, t): return (x - t) & 0xff
    def f_not_xor_k(x, k, t): return (~x ^ k) & 0xff
    def f_not_xor_t(x, k, t): return (~x ^ t) & 0xff
    def f_shl_k(x, k, t): return (x << (k & 7)) & 0xff
    def f_shr_k(x, k, t): return (x >> (k & 7)) & 0xff
    def f_rol_k(x, k, t): s = k & 7; return (((x << s) | (x >> (8 - s)))) & 0xff if s!=0 else x
    def f_ror_k(x, k, t): s = k & 7; return (((x >> s) | (x << (8 - s)))) & 0xff if s!=0 else x
    def f_id(x, k, t): return x
    def f_mul_k(x, k, t): return (x * (k + 1)) & 0xff

    candidates = [
        ("xor_k", f_xor_k),
        ("xor_t", f_xor_t),
        ("xor_kt", f_xor_kt),
        ("add_k", f_add_k),
        ("add_t", f_add_t),
        ("sub_k", f_sub_k),
        ("sub_t", f_sub_t),
        ("not_xor_k", f_not_xor_k),
        ("not_xor_t", f_not_xor_t),
        ("shl_k", f_shl_k),
        ("shr_k", f_shr_k),
        ("rol_k", f_rol_k),
        ("ror_k", f_ror_k),
        ("id", f_id),
        ("mul_k", f_mul_k),
    ]
    
    matches = 0
    for name_a, fn_a in candidates:
        for name_b, fn_b in candidates:
            ok = True
            for i in range(4):
                inp = PREFIX[i]
                k1 = key1[i] & 7
                k2 = key2[i]
                txt = text[i]
                req_b = b_outs[i]
                
                a_out = fn_a(inp, k1, txt)
                b_out = fn_b(a_out, k2, txt)
                
                if b_out != req_b:
                    ok = False
                    break
                    
            if ok:
                matches += 1
                print(f"[MATCH!] OP_A={name_a}, OP_B={name_b}")

    print(f"\nSearch complete. Total matching (OP_A, OP_B) pairs: {matches}")

if __name__ == "__main__":
    main()
