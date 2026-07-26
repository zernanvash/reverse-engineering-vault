# Permutation 2 (0x4018c6-0x40197c) reads from r15 (rsp+0x130) and writes to rsp/rsp+8 then to rsp+0x140.

# 4018c6: movzbl 0x3(%r15), %edx   -> byte 3
# 4018cb: movzbl 0xe(%r15), %eax   -> byte 14 (0xe)
# 4018d0: movzbl 0x6(%r15), %ecx   -> byte 6
# 4018d5: shl $8, %rdx
# 4018d9: or %rax, %rdx            -> (3<<8) | 14
# 4018dc: movzbl 0x9(%r15), %eax   -> byte 9
# 4018e1: shl $8, %rdx
# 4018e5: or %rax, %rdx            -> (3<<16) | (14<<8) | 9
# 4018e8: movzbl 0x4(%r15), %eax   -> byte 4
# 4018ed: shl $8, %rdx
# 4018f1: or %rax, %rdx            -> (3<<24) | (14<<16) | (9<<8) | 4
# 4018f4: movzbl 0xf(%r15), %eax   -> byte 15 (0xf)
# 4018f9: shl $8, %rdx
# 4018fd: or %rax, %rdx            -> (3<<32) | (14<<24) | (9<<16) | (4<<8) | 15
# 401900: movzbl 0xa(%r15), %eax   -> byte 10 (0xa)
# 401905: shl $8, %rdx
# 401909: or %rax, %rdx            -> (3<<40) | (14<<32) | (9<<24) | (4<<16) | (15<<8) | 10
# 40190c: movzbl 0x5(%r15), %eax   -> byte 5
# 401911: shl $8, %rdx
# 401915: or %rax, %rdx            -> (3<<48) | (14<<40) | (9<<32) | (4<<24) | (15<<16) | (10<<8) | 5
# 401918: movzbl 0xb(%r15), %eax   -> byte 11 (0xb)
# 40191d: shl $8, %rdx
# 401921: shl $8, %rax
# 401925: or %r8, %rdx             -> wait, what is in r8? Wait! Let's check 401925 carefully: or %r8, %rdx? Wait, r8 was loaded earlier at 401852? No, r8d at 401852 was S[0].
# Wait, let's trace 401918-401930 carefully!

