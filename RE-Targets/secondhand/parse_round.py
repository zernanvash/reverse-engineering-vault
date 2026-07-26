import z3

# Let's trace P1 and P2 by symbolic tracking!

# P1:
# Inputs in xmm0 (rsp+0x130) before P1/SubBytes: bytes in0..in15
# Registers/variables before 0x4017d0:
# al = in0
# edx = in10
# edi = in1
# esi = in8
# ecx = in9
# eax = in7 (at 401730: movzx eax, byte ptr [rsp+0xc7])
# edx = in11 (at 40173d: movzx edx, byte ptr [rsp+0x8b])
# ebp = in6 (at 40174d: movzx ebp, byte ptr [rsp+0xd6])
# r8d = in2 (at 40175d: movzx r8d, byte ptr [rsp+0x112])
# r9d = in3 (at 40176e: movzx r9d, byte ptr [rsp+0x103])
# r10d = in4 (at 40177f: movzx r10d, byte ptr [rsp+0xf4])
# r11d = in5 (at 401790: movzx r11d, byte ptr [rsp+0xe5])
# rsp+0x18 = in1 (rdi)
# rsp+0x20 = in8 (rsi)
# rsp+0x28 = in9 (rcx)
# rsp+0x38 = in11 (rdx)
# edx = in12 (at 4017b2: movzx edx, byte ptr [rsp+0x7c])
# ecx = in13 (at 4017bc: movzx ecx, byte ptr [rsp+0x6d])
# esi = in14 (at 4017c6: movzx esi, byte ptr [rsp+0x5e])
# edi = in15 (at 4017e9: movzx edi, byte ptr [rsp+0x4f])

# Now S-box lookup happens on each register!
# eax -> S[in7]
# ebp -> S[in6]
# r11d -> S[in5]
# r10d -> S[in4]
# r9d -> S[in3]
# r8d -> S[in2]
# edi -> S[in15]
# r9d -> S[in14] (overwrites r9d)
# edi -> S[in13] (overwrites edi)
# r8d -> S[in1] (overwrites r8d)  [via r11 = rsp+0x18 = in1]
# esi -> S[in12]
# r8d (rsp) -> S[in0] (saved at 40172d)
# ecx -> S[in11] [via r9 = rsp+0x38 = in11]
# ecx -> S[in10] [via rdi = rsp+0x30 = in10]
# ecx -> S[in9]  [via rcx = rsp+0x28 = in9]
# ecx -> S[in8]  [via rsi = rsp+0x20 = in8]

# Now tracing rax construction:
# rax starts with S[in7]
# 4017e5: shl rax, 8
# 4017f3: or rax, S[in6]   -> S[in7], S[in6]
# 4017fb: shl rax, 8
# 401804: or rax, S[in5]   -> S[in7], S[in6], S[in5]
# 401814: or rax, S[in4]   -> S[in7], S[in6], S[in5], S[in4]
# 40181b: or rax, S[in3] (Wait! r9d at 40181b was S[in3] from 4017ee) -> S[in7]..S[in3]
# 40182b: shl rax, 8
# 401837: or rax, S[in2] (r8d at 401837 was S[in2] from 4017f6) -> S[in7]..S[in2]
# 401843: shl rax, 8
# 40184f: or rax, S[in1] (r8d at 40184f was S[in1] from 40183a) -> S[in7]..S[in1]
# 40185f: shl rax, 8
# 401867: or rax, S[in0] (r8d at 401867 was S[in0] from 401852) -> S[in7]..S[in0]
# 401872: mov qword ptr [rsp], rax
# So low 8 bytes at [rsp] (bytes 0..7) are S[in0], S[in1], S[in2], S[in3], S[in4], S[in5], S[in6], S[in7] in little-endian order!

# Now tracing rdx construction (high 8 bytes):
# 401810: shl rdi, 8  (rdi was S[in15] from 4017ff)
# 401823: rsi = rdi (S[in15] << 8)
# 40182f: or rsi, r9 (r9 was S[in14] from 40181e) -> S[in15], S[in14]
# 40183f: shl rsi, 8
# 401847: rcx = rsi
# 401857: or rcx, rdi (rdi was S[in13] from 401826) -> S[in15], S[in14], S[in13]
# 401863: shl rcx, 8
# 40186a: rdx = rcx
# 401876: or rdx, rsi (esi was S[in12] from 40184a) -> S[in15]..S[in12]
# 40187e: shl rdx, 8
# 401882: or rdx, rcx (ecx was S[in11] from 40186d) -> S[in15]..S[in11]
# 40188d: shl rdx, 8
# 401891: or rdx, rcx (ecx was S[in10] from 401885) -> S[in15]..S[in10]
# 401899: shl rdx, 8
# 4018a2: or rdx, rcx (ecx was S[in9]  from 40189d) -> S[in15]..S[in9]
# 4018ad: shl rdx, 8
# 4018b1: or rdx, rcx (ecx was S[in8]  from 4018a5) -> S[in15]..S[in8]
# 4018b4: mov qword ptr [rsp+8], rdx
# So high 8 bytes at [rsp+8] (bytes 8..15) are S[in8]..S[in15]!

# Therefore, SubBytes + Permutation1 is SIMPLY:
# out[i] = S[in[i]] for i=0..15! (No permutation in P1, P1 is identity!)

print("Confirmed: SubBytes + P1 = out[i] = S[in[i]] for all 0..15!")

# NOW LET'S TRACE PERMUTATION 2 (0x4018c6-0x40197c):
# It reads from r15 (which is rsp+0x130, i.e., the result of SubBytes!).
# Let's call the SubBytes result bytes: B0, B1, ..., B15.

# Tracing rdx (which is stored to [rsp], i.e., bytes 0..7 of P2 output):
# 4018c6: rdx = B3
# 4018cb: rax = B14
# 4018d0: rcx = B6
# 4018d5: shl rdx, 8
# 4018d9: or rdx, rax  -> B3, B14
# 4018dc: rax = B9
# 4018e1: shl rdx, 8
# 4018e5: or rdx, rax  -> B3, B14, B9
# 4018e8: rax = B4
# 4018ed: shl rdx, 8
# 4018f1: or rdx, rax  -> B3, B14, B9, B4
# 4018f4: rax = B15
# 4018f9: shl rdx, 8
# 4018fd: or rdx, rax  -> B3, B14, B9, B4, B15
# 401900: rax = B10
# 401905: shl rdx, 8
# 401909: or rdx, rax  -> B3, B14, B9, B4, B15, B10
# 40190c: rax = B5
# 401911: shl rdx, 8
# 401915: or rdx, rax  -> B3, B14, B9, B4, B15, B10, B5
# 401918: rax = B11
# 40191d: shl rdx, 8
# 401921: shl rax, 8 (Wait! rax is shifted left 8! So rax = B11 << 8)
# 401925: or rdx, r8  (Wait! What was r8? At 401852, r8 was B0!)
# Wait! Let's check 401925 carefully: or rdx, r8!
# Wait! In 401915, rdx had B3, B14, B9, B4, B15, B10, B5 (7 bytes).
# Then at 40191d: shl rdx, 8 -> now rdx has 8 bytes space, low byte is 0!
# At 401925: or rdx, r8 -> low byte becomes r8 = B0!
# So rdx (bytes 0..7 of P2) = B0, B5, B10, B15, B4, B9, B14, B3 in little endian!
# Wait! In little endian:
# byte 0 = B0
# byte 1 = B5
# byte 2 = B10
# byte 3 = B15
# byte 4 = B4
# byte 5 = B9
# byte 6 = B14
# byte 7 = B3

# Now let's trace rax (which is stored to [rsp+8], i.e. bytes 8..15 of P2 output):
# At 401928: or rax, rcx  (rax was B11<<8, rcx was B6 from 4018d0) -> B11, B6
# 40192b: rcx = B1
# 401939: shl rax, 8
# 40193d: or rax, rcx  -> B11, B6, B1
# 401940: rcx = B12
# 401945: shl rax, 8
# 401949: or rax, rcx  -> B11, B6, B1, B12
# 40194c: rcx = B7
# 401951: shl rax, 8
# 401955: or rax, rcx  -> B11, B6, B1, B12, B7
# 401958: rcx = B2
# 40195d: shl rax, 8
# 401961: or rax, rcx  -> B11, B6, B1, B12, B7, B2
# 401964: rcx = B13
# 401969: shl rax, 8
# 40196d: or rax, rcx  -> B11, B6, B1, B12, B7, B2, B13
# 401970: rcx = B8
# 401975: shl rax, 8
# 401979: or rax, rcx  -> B11, B6, B1, B12, B7, B2, B13, B8
# 40197c: mov [rsp+8], rax

# So in little endian:
# byte 8  = B8
# byte 9  = B13
# byte 10 = B2
# byte 11 = B7
# byte 12 = B12
# byte 13 = B1
# byte 14 = B6
# byte 15 = B11

P2_map = [0, 5, 10, 15, 4, 9, 14, 3, 8, 13, 2, 7, 12, 1, 6, 11]
print("P2 mapping (output index -> input index):", P2_map)
print("Is P2 a valid permutation?", sorted(P2_map) == list(range(16)))

