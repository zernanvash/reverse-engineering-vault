# Let's check if the initial input XOR mask is applied inside threat_level_midnight or before calling it!
# In 0x4016b0:
# movdqa 0x160(%rsp, %rax, 1), %xmm0
# pxor 0x130(%rsp), %xmm0
# Wait! rsp+0x160 is round key 0!
# rsp+0x130 is the input state passed in!
# Wait! rsp+0x150 is prng_bytes[:16]! Is [rsp+0x150] XORed with state BEFORE round 0 loop?
