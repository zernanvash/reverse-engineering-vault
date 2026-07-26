#!/usr/bin/env python3
"""Search for OP_A and OP_B stateful models transforming 0 → Y sequence."""

key1 = [3,7,1,5,2,6,4,0, 3,7,1,5,2,6,4,0]
key2 = [3,2,3,2,5,7,2,3, 5,7,2,3,5,7,2,3]
key3 = [0x11,0x7a,0x35,0x90,0x7e,0x88,0xb0,0x59,0x79,0x7f,0x56,0x6a,0x3a,0x10,0xe9,0x05]

# Compute Y from Rune 3 inversion
chain = 0xa5
carry = 0
Y = []
for i in range(16):
    y = key3[i] ^ chain ^ carry
    Y.append(y)
    carry = y & chain
    chain = key3[i]

print("Y:", [hex(y) for y in Y])

# ─── Model 1: OP_A returns (state >> key1[i]&7) or single-bit selectors ───
# Single-bit hypothesis: OP_A returns a single bit (0 or 1) selected by key1&7
# from an internal byte. Then OP_B extends it.
print("\n=== Model: OP_A returns single bit from state ===")
for ob_type in ['xor', 'add', 'sub', 'ror', 'rol']:
    # For each iter, compute what A_i must be
    A = []
    valid = True
    for i in range(16):
        y = Y[i]
        k2 = key2[i]
        if ob_type == 'xor': a = y ^ k2
        elif ob_type == 'add': a = (y - k2) & 0xff
        elif ob_type == 'sub': a = (y + k2) & 0xff
        elif ob_type == 'ror': a = ((y << (k2 & 7)) | (y >> (8 - (k2 & 7)))) & 0xff
        elif ob_type == 'rol': a = ((y >> (k2 & 7)) | (y << (8 - (k2 & 7)))) & 0xff
        A.append(a)
    # For each sel value, check if bit extraction could work
    all_ok_sel = {}
    for sel in range(8):
        indices = [i for i in range(16) if key1[i]&7 == sel]
        vals = [A[i] for i in indices]
        # If A_i is always 0 or 1 (single bit), then it could be a bit read
        if all(v in (0, 1) for v in vals):
            all_ok_sel[sel] = True
        else:
            all_ok_sel[sel] = False
    matching = sum(1 for v in all_ok_sel.values() if v)
    if matching > 0:
        print(f"  OP_B={ob_type}: {matching}/8 selectors have only 0/1 values")

# ─── Model 2: OP_A reads from 8-byte table, table is text ───
# text = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f, 0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]
# If table[sel] = text[sel] or text[sel+8], does OP_B map it to Y?
print("\n=== Model: Table = first 8 bytes of text ===")
text8 = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f]
for ob_type in ['xor', 'add', 'sub']:
    ok = True
    for i in range(16):
        y = Y[i]
        k2 = key2[i]
        sel = key1[i] & 7
        t = text8[sel]
        if ob_type == 'xor':
            if (t ^ k2) != y:
                # Could be stateful: the table value changes
                pass
    # Check if first-8 values work without state
    ok_first8 = True
    for i in range(8):
        y = Y[i]; k2 = key2[i]; sel = key1[i] & 7; t = text8[sel]
        if ob_type == 'xor' and (t ^ k2) != y: ok_first8 = False
        elif ob_type == 'add' and (t + k2) & 0xff != y: ok_first8 = False
        elif ob_type == 'sub' and (t - k2) & 0xff != y: ok_first8 = False
    print(f"  OP_B={ob_type}: first-8 match table={ok_first8}")

print("\n=== Model: Table = text xor-chain, updated after each use ===")
# If table[sel] starts from text and gets XORed with Y after each use
table = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f]
for ob_type in ['xor', 'add', 'sub']:
    t = list(table)
    match = True
    for i in range(16):
        sel = key1[i] & 7
        k2 = key2[i]
        y = Y[i]
        if ob_type == 'xor':
            computed = (t[sel] ^ k2) & 0xff
            # Try updating table AFTER use
            t[sel] = (t[sel] ^ y) & 0xff
        elif ob_type == 'add':
            computed = (t[sel] + k2) & 0xff
            t[sel] = (t[sel] + y) & 0xff
        elif ob_type == 'sub':
            computed = (t[sel] - k2) & 0xff
            t[sel] = (t[sel] - y) & 0xff
        if computed != y:
            match = False
            break
    print(f"  OP_B={ob_type} table^=Y: match={match}")

# ─── Model 3: 8-byte table initialized from Y values themselves ───
# The initial table could be derived from the first 8 Y values in some way
print("\n=== Model: 8-byte table = first 8 Y values ===")
table_8y = Y[:8]
for ob_type in ['xor', 'add', 'sub']:
    t = list(table_8y)
    match = True
    for i in range(16):
        sel = key1[i] & 7
        k2 = key2[i]
        y = Y[i]
        if ob_type == 'xor':
            computed = (t[sel] ^ k2) & 0xff
            t[sel] = y  # update table with current Y
        elif ob_type == 'add':
            computed = (t[sel] + k2) & 0xff
            t[sel] = (t[sel] + y) & 0xff
        elif ob_type == 'sub':
            computed = (t[sel] - k2) & 0xff
            t[sel] = (t[sel] - y) & 0xff
        if computed != y:
            match = False
            break
    if match:
        print(f"  OP_B={ob_type} table=Y: MATCH!")
    else:
        print(f"  OP_B={ob_type} table=Y: no match")

# ─── Model 4: OP_A returns Y_prev (previous iteration's Y value) ───
# state is just the previous Y
print("\n=== Model: OP_A returns prev Y ^ sel, OP_B is XOR ===")
# state_i initialized to 0xa5, OP_A(_, sel) = state_i ^ sel, state_next = Y_i
state = 0xa5
ok = True
for i in range(16):
    sel = key1[i] & 7
    k2 = key2[i]
    y = Y[i]
    a_out = state ^ sel  # OP_A returns state ^ selector
    b_out = (a_out ^ k2) & 0xff
    if b_out != y:
        ok = False
        break
    state = y  # state = previous Y
print(f"  OP_A=state^sel, OP_B=XOR, state=Y_prev: {ok}")

state = 0xa5
ok = True
for i in range(16):
    sel = key1[i] & 7
    k2 = key2[i]
    y = Y[i]
    a_out = state ^ sel  # OP_A
    b_out = (a_out ^ k2) & 0xff
    if b_out != y:
        ok = False
        break
    state = key3[i]  # state = previous output (key3 = chain)
print(f"  OP_A=state^sel, OP_B=XOR, state=key3_prev: {ok}")

# ─── Model 5: OP_A returns sel value (identity on rs2) ───
# rs2 = key1[i]&7, OP_A returns that value
print("\n=== Model: OP_A = identity (returns key1[i]&7), OP_B varies ===")
for ob_type in ['xor', 'add', 'sub']:
    ok = True
    for i in range(16):
        sel = key1[i] & 7
        k2 = key2[i]
        y = Y[i]
        if ob_type == 'xor' and (sel ^ k2) != y: ok = False
        elif ob_type == 'add' and (sel + k2) & 0xff != y: ok = False
        elif ob_type == 'sub' and (sel - k2) & 0xff != y: ok = False
    print(f"  OP_B={ob_type}: {ok}")

# ─── Model 6: OP_A = NOT(rs1) ───
# rs1 = 0, so NOT(0) = 0xff
print("\n=== Model: OP_A = NOT(rs1) = 0xff, OP_B varies ===")
for ob_type in ['xor', 'add', 'sub']:
    ok = True
    for i in range(16):
        k2 = key2[i]
        y = Y[i]
        if ob_type == 'xor' and (0xff ^ k2) != y: ok = False
        elif ob_type == 'add' and (0xff + k2) & 0xff != y: ok = False
        elif ob_type == 'sub' and (0xff - k2) & 0xff != y: ok = False
    print(f"  OP_B={ob_type}: {ok}")

# ─── Model 7: OP_A = AND with state byte ───
print("\n=== Model: OP_A = state & (sel+1) or similar ===")

# ─── Model 8: stateful LFSR-like ───
# OP_A returns a byte from LFSR(state), indexed by sel
# LFSR polynomial x^8 + x^4 + x^3 + x^2 + 1
print("\n=== Model: LFSR-based ===")
def lfsr_step(s):
    bit = ((s >> 7) ^ (s >> 3) ^ (s >> 2) ^ (s >> 1)) & 1
    return ((s << 1) | bit) & 0xff

state = 0xa5
for ob_type in ['xor', 'add']:
    s = state
    ok = True
    for i in range(16):
        sel = key1[i] & 7
        k2 = key2[i]
        y = Y[i]
        a_out = s  # OP_A returns current LFSR state
        if ob_type == 'xor': computed = (a_out ^ k2) & 0xff
        elif ob_type == 'add': computed = (a_out + k2) & 0xff
        elif ob_type == 'sub': computed = (a_out - k2) & 0xff
        if computed != y:
            ok = False
            break
        s = lfsr_step(s)  # step LFSR
    print(f"  OP_A=LFSR_state, OP_B={ob_type}: {ok}")

# ─── Model 9: stack-based or queue ───
print("\n=== Model: ROTATE state by sel each iter ===")
# OP_A returns state, OP_B XOR with key2, state_next = Y_i
state = 0xa5
ok = True
for i in range(16):
    sel = key1[i] & 7
    k2 = key2[i]
    y = Y[i]
    a_out = state
    computed = (a_out ^ k2) & 0xff
    if computed != y:
        ok = False
        break
    state = ((state << sel) | (state >> (8 - sel))) & 0xff if sel else state
    state ^= y
print(f"  state_rotate ^= Y: {ok}")

# ─── Model 10: brute-force OP_A table update rules ───
# Try: 8-entry table T[0..7], initialized from various sources
# Each iter: A_out = T[sel], then T[sel] updated by rule
print("\n=== Brute-force: OP_A table with compact update ===")
import itertools

# If table is initialized to some known 8-byte value and updated per iteration
# Try table = first 8 Y values, and update is T[sel] = Y_i
# But T[] is indexed by sel, and there are 4 duplicate uses of some sels

# The duplicate sels prove that OP_A's table changes between iterations
# For sel=2: iter 4 (A=0xCE for OB=XOR) and iter 12 (A=0x41)
# For sel=6: iter 5 (A=0x71) and iter 13 (A=0x6D)
# For sel=4: iter 6 (A=0x4C) and iter 14 (A=0xD1)
# For sel=0: iter 7 (A=0xE2) and iter 15 (A=0xFF)

# The question is: what update rule transforms T[2] from 0xCE → 0x41
# between iteration 4 and iteration 12?

# In between: iters 5,6,7,8,9,10,11 use OTHER sels
# If T[2] was NOT accessed in between, it couldn't change just from other sels
# UNLESS updates to other sels affect it (shared state)

# What if there's a SINGLE state byte, and sel selects which bit/rotation?
print("\n=== Key insight: same sel always gets same initial value pattern ===")
# For each sel, the 2nd appearance always produces a different value:
# The state must change between first and second occurrence
# The state change could depend on: Y_i, key3[i], chain, counter, etc.

# Let me try: OP_A has single state byte S, initialized to 0xa5
# OP_A(_, sel) = ROR(S, sel) (bit rotation by selector amount)
# OP_B(A, k2) = ... some function producing Y_i
# S is updated each iter

# We can compute what S must be at each step for a given (OP_A, OP_B) model
# and check if S follows a consistent update rule

# Try all combinations of:
# - OP_A = { ROR state by sel, ROL state by sel, state ^ sel table, state + sel, state - sel }
# - OP_B = { XOR with k2, ADD k2, SUB k2 }
# - State update = { S = Y_i, S = key3[i], S = S ^ Y_i, S = S + Y_i, S += 1 }

op_a_funcs = {
    'ror': lambda s, sel: ((s >> sel) | (s << (8 - sel))) & 0xff if sel else s,
    'rol': lambda s, sel: ((s << sel) | (s >> (8 - sel))) & 0xff if sel else s,
    'xor': lambda s, sel: s ^ sel,
    'add': lambda s, sel: (s + sel) & 0xff,
    'sub': lambda s, sel: (s - sel) & 0xff,
    'and': lambda s, sel: s & (1 << sel),
    'or':  lambda s, sel: s | (1 << sel),
}

op_b_funcs = {
    'xor': lambda a, k2: a ^ k2,
    'add': lambda a, k2: (a + k2) & 0xff,
    'sub': lambda a, k2: (a - k2) & 0xff,
    'xor_not': lambda a, k2: a ^ (~k2 & 0xff),
}

update_funcs = {
    'Y': lambda s, i: Y[i],
    'key3': lambda s, i: key3[i],
    's_xor_Y': lambda s, i: (s ^ Y[i]) & 0xff,
    's_add_Y': lambda s, i: (s + Y[i]) & 0xff,
    's_sub_Y': lambda s, i: (s - Y[i]) & 0xff,
    's_xor_key3': lambda s, i: (s ^ key3[i]) & 0xff,
    's_add_1': lambda s, i: (s + 1) & 0xff,
    's_add_key2': lambda s, i: (s + key2[i]) & 0xff,
    's_xor_key2': lambda s, i: (s ^ key2[i]) & 0xff,
    's_ror_1': lambda s, i: ((s >> 1) | (s << 7)) & 0xff,
}

found = 0
for a_name, a_fn in op_a_funcs.items():
    for b_name, b_fn in op_b_funcs.items():
        for u_name, u_fn in update_funcs.items():
            s = 0xa5  # initial state
            ok = True
            for i in range(16):
                sel = key1[i] & 7
                k2 = key2[i]
                y = Y[i]
                a_out = a_fn(s, sel)
                computed = b_fn(a_out, k2)
                if computed != y:
                    ok = False
                    break
                s = u_fn(s, i)  # update state
            if ok:
                found += 1
                print(f"  MATCH! OP_A={a_name}, OP_B={b_name}, update={u_name}")

if found == 0:
    print("  (no single-state model found)")

# ─── Model 11: 8-byte table with specific initial values ───
# If the table is initialized to 8 known values that we can determine
print("\n=== Model: OP_A = table[sel], OP_B = XOR, table[...^...], update unknown ===")
# For a given OP_B, we can compute what A_i should be
# Then we know T[sel] at time of use = A_i
# For sel values used twice: T[2] = [0xCE at i=4, 0x41 at i=12], etc.
# The difference is the update between uses.

# What if OP_A has table T[0..7] initialized to some known values,
# and each iteration, one table entry is overwritten with Y_i or key3[i]?
# T[sel] = Y_i (or key3[i]) after the read

# If T[sel] = Y_i after read, then:
# For sel=2: iter 4 → T[2]=0xCB (but we need 0xCE for OP_B=XOR... no, that's computing A, not Y)
# Wait, OP_B takes A_out and key2 to produce Y. If OP_B = XOR: Y = A ^ key2, so A = Y ^ key2
# If T[sel] = A after usage: T[2] = 0xCE after iter 4
# Then at iter 12: T[2] should still be 0xCE (if no other operation modified it)
# But we need T[2] = 0x41 at iter 12! These differ, so either:
#   1. T[2] was modified between iter 4 and iter 12 (by operations on other sels)
#   2. T[2] wasn't the update

# Option: T is the same as the chain? But chain is a2, and CUSTOM-0 only has access to a0 and a1

# Let me try: the 8 table entries are the 8 bits of the chain byte?
# OP_A(_, sel) = (chain >> sel) & 1  → single bit
# Then OP_B extends to full byte: OP_B(bit, k2) = bit ? something : something else
# Let's test: if OP_A returns a single bit, and OP_B = k2 * bit or bit ? k2 : 0
print("\n=== Model: OP_A = bit from state, OP_B = scaled by bit ===")
# If A_out is 0 or 1 (one bit):
for bit_pos in range(8):
    s = 0xa5
    ok = True
    for i in range(16):
        sel = key1[i] & 7
        k2 = key2[i]
        y = Y[i]
        bit = (s >> bit_pos) & 1  # OP_A returns this bit
        # OP_B: try bit ? k2 : 0, or bit ? ~k2 : 0, or k2 ^ bit*0xff
        computed = y  # placeholder
        ok = False  # too many combos, skip for now
print("  (skipped, too many bit combos)")

# ─── Model 12: text string IS the required state, accessed as 16-byte ───
# What if the "keep your steel" text is the 16-byte "key" for all operations,
# shared between OP_A and OP_B as some form of initialization?
# text[0:8] could be the initial OP_A table
# text[8:16] could be the initial OP_B table
print("\n=== Model: OP_A table = text[0:8], OP_B table = text[8:16] ===")
text_a = [0x20, 0x6b, 0x65, 0x65, 0x70, 0x20, 0x79, 0x6f]  # " keep yo"
text_b = [0x75, 0x72, 0x20, 0x73, 0x74, 0x65, 0x65, 0x6c]  # "ur steel"

# Test various compositions
for a_op in ['xor', 'add', 'sub', 'ror', 'rol']:
    for b_op in ['xor', 'add', 'sub']:
        t_a = list(text_a)
        t_b = list(text_b)
        ok = True
        for i in range(16):
            sel = key1[i] & 7
            k2 = key2[i]
            y = Y[i]
            if a_op == 'xor': a_out = t_a[sel] ^ 0
            elif a_op == 'add': a_out = (t_a[sel] + 0) & 0xff
            elif a_op == 'sub': a_out = (t_a[sel] - 0) & 0xff
            elif a_op == 'ror': a_out = ((0 >> sel) | (0 << (8-sel))) & 0xff if sel else 0
            elif a_op == 'rol': a_out = ((0 << sel) | (0 >> (8-sel))) & 0xff if sel else 0
            if b_op == 'xor': computed = a_out ^ k2
            elif b_op == 'add': computed = (a_out + k2) & 0xff
            elif b_op == 'sub': computed = (a_out - k2) & 0xff
            if computed != y:
                ok = False
                break
            # Update tables?
            t_a[sel] = y
            t_b[sel] = key3[i]
        if ok:
            print(f"  MATCH! a_op={a_op} b_op={b_op}")

# ─── Model 13: try that OP_A returns text byte, OP_B XORs with key2 ───
# but stateful: text bytes are modified each iter
print("\n=== Model: OP_A = text[i] (NOT indexed by sel!), OP_B = XOR ===")
# What if sel doesn't matter for OP_A? OP_A just returns some function of buf[i] (=0)?
# Then all iterations with same key2 should have same result (but they don't).
# So sel must matter, or state matters.

# ─── Model 14: cumulative XOR ───
print("\n=== Model: cumulative XOR (cinderbound-style) ===")
# cinderbound: result[i] = flag[i] ^ key ^ ((i*13)&0xff); key ^= result[i]
# Here flag[i] = 0, so: result[i] = key ^ ((i*13)&0xff); key ^= result[i]
# That gives: result[i] ^ result[i-1] = ... pattern
key_cinder = 0xa5
ok = True
for i in range(16):
    expected = (key_cinder ^ ((i*13) & 0xff)) & 0xff
    if expected != Y[i]:
        ok = False
    key_cinder ^= expected
print(f"  cinderbound direct: {ok}")

# cinderbound with shift twist
key_c = 0xa5
ok = True
for i in range(16):
    expected = (key_c ^ ((i*7) & 0xff)) & 0xff
    if expected != Y[i]:
        ok = False
    key_c ^= expected
print(f"  cinderbound *7: {ok}")

# ─── Model 15: exhaustive single-state byte machine ───
# The simplest possible state machine that could work:
# state trans from s to s', output depends on (state, sel, k2, i)

# Try: OP_A = state, OP_B = something depending on k2 and i
# If OP_B = XOR ^ key2, then Y = state ^ key2 → state = Y ^ key2  
# Implied states: [0xb7, 0xcd, 0x4d, 0xed, 0xce, 0x71, 0x4c, 0xe2, 0x85, 0x01, 0x2b, 0x16, 0x41, 0x6d, 0xd1, 0xff]
# Check if this sequence has a simple recurrence:
s_implied = [Y[i] ^ key2[i] for i in range(16)]
print(f"\nImplied states (OP_A=state, OP_B=XOR): {[hex(s) for s in s_implied]}")
# Try: s_{i+1} = (s_i * K) & 0xff
for K in range(256):
    ok = True
    for i in range(15):
        nxt = (s_implied[i] * K) & 0xff
        if nxt != s_implied[i+1]:
            ok = False
            break
    if ok:
        print(f"  s*{K} recurrence: FOUND!")

# Try: s_{i+1} = s_i ^ K
for K in range(256):
    ok = True
    for i in range(15):
        nxt = (s_implied[i] ^ K) & 0xff
        if nxt != s_implied[i+1]:
            ok = False
            break
    if ok:
        print(f"  s^{K} recurrence: FOUND!")

# Try: s_{i+1} = (s_i + K) & 0xff
for K in range(256):
    ok = True
    for i in range(15):
        nxt = (s_implied[i] + K) & 0xff
        if nxt != s_implied[i+1]:
            ok = False
            break
    if ok:
        print(f"  s+{K} recurrence: FOUND!")

# Trying more: s_{i+1} depends on i or sel or key2 as well
# What if s_{i+1} = s_i ^ key2[i]?
ok = True
for i in range(15):
    nxt = (s_implied[i] ^ key2[i]) & 0xff
    if nxt != s_implied[i+1]:
        ok = False
        break
print(f"  s_next = s ^ key2[i]: {ok}")

# s_{i+1} = s_i ^ sel_i
ok = True
for i in range(15):
    nxt = (s_implied[i] ^ (key1[i]&7)) & 0xff
    if nxt != s_implied[i+1]:
        ok = False
        break
print(f"  s_next = s ^ sel: {ok}")

# s_{i+1} = (s_i + key2[i]) & 0xff
ok = True
for i in range(15):
    nxt = (s_implied[i] + key2[i]) & 0xff
    if nxt != s_implied[i+1]:
        ok = False
        break
print(f"  s_next = s + key2[i]: {ok}")

# s_{i+1} = (s_i + sel_i) & 0xff
ok = True
for i in range(15):
    nxt = (s_implied[i] + (key1[i]&7)) & 0xff
    if nxt != s_implied[i+1]:
        ok = False
        break
print(f"  s_next = s + sel: {ok}")

# s_{i+1} = (s_i * (1+key2[i])) & 0xff
ok = True
for i in range(15):
    nxt = (s_implied[i] * (1+key2[i])) & 0xff
    if nxt != s_implied[i+1]:
        ok = False
        break
print(f"  s_next = s * (1+k2): {ok}")

# Try combined models where state update uses Y[i] or key3[i]
for use_val in ['Y', 'key3']:
    val = {'Y': Y, 'key3': key3}[use_val]
    for op in ['xor', 'add', 'sub']:
        ok = True
        for i in range(15):
            nxt = s_implied[i]
            if op == 'xor': nxt ^= val[i]
            elif op == 'add': nxt = (nxt + val[i]) & 0xff
            elif op == 'sub': nxt = (nxt - val[i]) & 0xff
            if nxt != s_implied[i+1]:
                ok = False
                break
        if ok:
            print(f"  s_next = s {op} {use_val}: FOUND!")

# Try: s cycles through a known pattern (not dependent on previous state)
# If s_i depends on i alone (like a counter or LFSR)
for feedback in range(256):
    s = feedback
    ok = True
    for i in range(16):
        if s != s_implied[i]:
            ok = False
            break
        # What updates s between iterations?
        # s = (s + key1[i]&7 + key2[i]) & 0xff
        s = (s + (key1[i]&7) + key2[i]) & 0xff
    if ok:
        print(f"  s cycles with s_{i+1} = s + sel + k2: FOUND! feedback={feedback}")
        break

# Try the inverse: s_{i+1} depends on Y[i] and key1/key2
# s_{i+1} = f(s_i, Y[i], key1[i]&7, key2[i], i)
# We can compute this from the data since we know all values.

print("\n=== Analyze s_implied transitions ===")
for i in range(15):
    s_cur = s_implied[i]
    s_nxt = s_implied[i+1]
    y = Y[i]
    sel = key1[i]&7
    k2 = key2[i]
    print(f"  i={i}: s=0x{s_cur:02x} -> 0x{s_nxt:02x} | Y=0x{y:02x} sel={sel} k2={k2} | xor={s_cur^s_nxt:02x} add={(s_nxt-s_cur)&0xff:02x}")

# s_diff = s_nxt ^ s_cur for each step
# Does s_diff = something simple?
s_diffs = [s_implied[i+1] ^ s_implied[i] for i in range(15)]
print(f"s_diffs: {[hex(d) for d in s_diffs]}")
