import sys

# Let's inspect 0x4016c9 to 0x4018be byte loads from xmm0 / rsp+0x130 offset
# After pxor at 0x4016c0, xmm0 is written to rsp+0x130.
# Also xmm0 is written to rsp+0x90, rsp+0x120, rsp+0xc0, rsp+0xb0, rsp+0xa0, rsp+0x80, rsp+0xd0, rsp+0x110, rsp+0x100, rsp+0xf0, rsp+0xe0, rsp+0x70, rsp+0x60, rsp+0x50, rsp+0x40.
# Notice that xmm0 is 16 bytes.
# So rsp+0x90 has bytes 0..15.
# Movzbl 0x9a(%rsp) -> byte at 0x9a - 0x90 = 0x0a = 10.
# Movzbl 0x121(%rsp) -> byte at 0x121 - 0x120 = 1.
# Movzbl 0xb8(%rsp) -> byte at 0xb8 - 0xb0 = 8.
# Movzbl 0xa9(%rsp) -> byte at 0xa9 - 0xa0 = 9.
# Movzbl 0xc7(%rsp) -> byte at 0xc7 - 0xc0 = 7.
# Movzbl 0x8b(%rsp) -> byte at 0x8b - 0x80 = 11.
# Movzbl 0xd6(%rsp) -> byte at 0xd6 - 0xd0 = 6.
# Movzbl 0x112(%rsp) -> byte at 0x112 - 0x110 = 2.
# Movzbl 0x103(%rsp) -> byte at 0x103 - 0x100 = 3.
# Movzbl 0xf4(%rsp) -> byte at 0xf4 - 0xf0 = 4.
# Movzbl 0xe5(%rsp) -> byte at 0xe5 - 0xe0 = 5.
# Movzbl 0x7c(%rsp) -> byte at 0x7c - 0x70 = 12.
# Movzbl 0x6d(%rsp) -> byte at 0x6d - 0x60 = 13.
# Movzbl 0x5e(%rsp) -> byte at 0x5e - 0x50 = 14.
# Movzbl 0x4f(%rsp) -> byte at 0x4f - 0x40 = 15.
# And al comes from movd %xmm0, %eax -> byte 0.

# So the loaded bytes are:
# byte 0: al (0)
# byte 10: rdx (0x9a - 0x90 = 10)
# byte 1: rdi (0x121 - 0x120 = 1)
# byte 8: rsi (0xb8 - 0xb0 = 8)
# byte 9: rcx (0xa9 - 0xa0 = 9)
# byte 7: eax (0xc7 - 0xc0 = 7)
# byte 11: rdx (0x8b - 0x80 = 11)
# byte 6: rbp (0xd6 - 0xd0 = 6)
# byte 2: r8 (0x112 - 0x110 = 2)
# byte 3: r9 (0x103 - 0x100 = 3)
# byte 4: r10 (0xf4 - 0xf0 = 4)
# byte 5: r11 (0xe5 - 0xe0 = 5)
# byte 12: rdx (0x7c - 0x70 = 12)
# byte 13: rcx (0x6d - 0x60 = 13)
# byte 14: rsi (0x5e - 0x50 = 14)
# byte 15: rdi (0x4f - 0x40 = 15)

# Then each byte is looked up in S-box (via table in r13):
# 4016d8: movzbl (%rax,%r13,1),%eax  -> S[byte 0]
# 4017d0: movzbl (%rax,%r13,1),%eax  -> wait, rax here is byte 7 (from 401730 movzbl 0xc7(%rsp), %eax) -> S[byte 7]
# 4017d5: movzbl 0x0(%rbp,%r13,1),%ebp -> S[byte 6]
# 4017db: movzbl (%r11,%r13,1),%r11d -> S[byte 5]
# 4017e0: movzbl (%r10,%r13,1),%r10d -> S[byte 4]
# 4017ee: movzbl (%r9,%r13,1),%r9d   -> S[byte 3]
# 4017f6: movzbl (%r8,%r13,1),%r8d   -> S[byte 2]
# 4017ff: movzbl (%rdi,%r13,1),%edi  -> S[byte 15] (rdi was 0x4f(%rsp)=15 at 4017e9)
# 40181e: movzbl (%rsi,%r13,1),%r9d  -> S[byte 14] (rsi was 0x5e(%rsp)=14 at 4017c6)
# 401826: movzbl (%rcx,%r13,1),%edi  -> S[byte 13] (rcx was 0x6d(%rsp)=13 at 4017bc)
# 40183a: movzbl (%r11,%r13,1),%r8d  -> r11 was 0x18(%rsp)=rdi=byte 1 -> S[byte 1]
# 40184a: movzbl (%rdx,%r13,1),%esi  -> rdx was 0x7c(%rsp)=12 -> S[byte 12]
# 401852: movzbl (%rsp),%r8d         -> rsp has S[byte 0] from 40172d mov %al, (%rsp)
# 40186d: movzbl (%r9,%r13,1),%ecx   -> r9 was 0x38(%rsp)=rdx=byte 11 -> S[byte 11]
# 401885: movzbl (%rdi,%r13,1),%ecx  -> rdi was 0x30(%rsp)=rdx=byte 10 -> S[byte 10]
# 40189d: movzbl (%rcx,%r13,1),%ecx  -> rcx was 0x28(%rsp)=rcx=byte 9 -> S[byte 9]
# 4018a5: movzbl (%rsi,%r13,1),%ecx  -> rsi was 0x20(%rsp)=rsi=byte 8 -> S[byte 8]

# Now let's trace how the 64-bit words at (%rsp) [bytes 0..7] and 0x8(%rsp) [bytes 8..15] are constructed!
# Look at the SHL $8 and OR operations:
# First word rax (stored to (%rsp)):
# 4017e5: shl $8, %rax (rax has S[7])
# 4017f3: or %rbp, %rax (S[7]<<8 | S[6])
# 4017fb: shl $8, %rax
# 401804: or %r11, %rax (S[7]<<16 | S[6]<<8 | S[5])
# 40180c: shl $8, %rax
# 401814: or %r10, %rax (S[7]<<24 | S[6]<<16 | S[5]<<8 | S[4])
# 401817: shl $8, %rax
# 40181b: or %r9, %rax  (S[7]<<32 | S[6]<<24 | S[5]<<16 | S[4]<<8 | S[3])
# 40182b: shl $8, %rax
# 401837: or %r8, %rax  (S[7]<<40 | S[6]<<32 | S[5]<<24 | S[4]<<16 | S[3]<<8 | S[2])
# 401843: shl $8, %rax
# 40184f: or %r8, %rax  (S[7]<<48 | S[6]<<40 | S[5]<<32 | S[4]<<24 | S[3]<<16 | S[2]<<8 | S[1])
# 40185f: shl $8, %rax
# 401867: or %r8, %rax  (S[7]<<56 | S[6]<<48 | S[5]<<40 | S[4]<<32 | S[3]<<24 | S[2]<<16 | S[1]<<8 | S[0])
# 401872: mov %rax, (%rsp)

# In little-endian byte ordering, a 64-bit integer formed by shifting left 8 times and ORing:
# byte 0 = S[0]
# byte 1 = S[1]
# byte 2 = S[2]
# byte 3 = S[3]
# byte 4 = S[4]
# byte 5 = S[5]
# byte 6 = S[6]
# byte 7 = S[7]
# Wait! S[0..7] in positions 0..7! That means Permutation1 for bytes 0..7 is identity S[i] -> i!

# Let's trace second word rdx (stored to 0x8(%rsp)):
# 401810: shl $8, %rdi (rdi has S[15])
# 401823: mov %rdi, %rsi
# 40182f: or %r9, %rsi (S[15]<<8 | S[14])
# 40183f: shl $8, %rsi
# 401847: mov %rsi, %rcx
# 401857: or %rdi, %rcx (S[15]<<16 | S[14]<<8 | S[13])
# 401863: shl $8, %rcx
# 40186a: mov %rcx, %rdx
# 401876: or %rsi, %rdx (S[15]<<24 | S[14]<<16 | S[13]<<8 | S[12])
# 40187e: shl $8, %rdx
# 401882: or %rcx, %rdx (S[15]<<32 | S[14]<<24 | S[13]<<16 | S[12]<<8 | S[11])
# 40188d: shl $8, %rdx
# 401891: or %rcx, %rdx (S[15]<<40 | S[14]<<32 | S[13]<<24 | S[12]<<16 | S[11]<<8 | S[10])
# 401899: shl $8, %rdx
# 4018a2: or %rcx, %rdx (S[15]<<48 | S[14]<<40 | S[13]<<32 | S[12]<<24 | S[11]<<16 | S[10]<<8 | S[9])
# 4018ad: shl $8, %rdx
# 4018b1: or %rcx, %rdx (S[15]<<56 | S[14]<<48 | S[13]<<40 | S[12]<<32 | S[11]<<24 | S[10]<<16 | S[9]<<8 | S[8])
# 4018b4: mov %rdx, 0x8(%rsp)

# Byte 8..15 in little endian:
# byte 8 = S[8]
# byte 9 = S[9]
# byte 10 = S[10]
# byte 11 = S[11]
# byte 12 = S[12]
# byte 13 = S[13]
# byte 14 = S[14]
# byte 15 = S[15]

print("Permutation 1 is IDENTITY: S[i] -> position i!")
