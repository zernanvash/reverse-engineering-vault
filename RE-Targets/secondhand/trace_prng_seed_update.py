# Let's double check PRNG state update!
# 0x401640: mov rax, rdx
# 0x401643: add rcx, 1
# 0x401647: shr rax, 30
# 0x40164b: xor rax, rdx
# 0x40164e: imul rax, rsi
# 0x401652: mov rdx, rax
# 0x401655: shr rdx, 27
# 0x401659: xor rdx, rax
# 0x40165c: mov byte ptr [rcx-1], dl
# 0x40165f: cmp rcx, r13

# Wait! Look at 0x401640: mov rax, rdx!
# In iteration 0: rdx = seed.
# rax = seed.
# rax = (seed ^ (seed >> 30)) * 0x100000001b3
# 401652: mov rdx, rax   (rdx = new_val)
# 401655: shr rdx, 27   (rdx = new_val >> 27)
# 401659: xor rdx, rax   (rdx = (new_val >> 27) ^ new_val)
# 40165c: store dl
# Next iteration: 401640: mov rax, rdx!
# IT LOADS rdx FROM 401659 AS THE SEED FOR NEXT ITERATION!

# In full_solve.py, I did:
#   curr = (x2 ^ (x2 >> 27)) & 0xffffffffffffffff
# Which IS loading (new_val >> 27) ^ new_val as the seed!
# What if the seed for next iteration was just `rax` (before xor rdx, rax)?
# Wait! 401659 modified `rdx`! 401640 does `mov rax, rdx`! So it MUST be rdx (the modified value)!
