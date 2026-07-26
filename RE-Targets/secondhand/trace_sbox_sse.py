# Let's inspect the SIMD S-box generation (0x4015e9 - 0x40160d)!
# xmm8 = input byte x (vectorized)
# 4015ee: paddb xmm0, xmm8   -> 2x
# 4015f3: paddb xmm0, xmm0   -> 4x
# 4015f7: paddb xmm0, xmm0   -> 8x
# 4015fb: psubb xmm0, xmm8   -> 7x
# 401600: paddb xmm0, xmm0   -> 14x
# 401604: paddb xmm0, xmm0   -> 28x
# 401608: psubb xmm0, xmm8   -> 27x !!
# 40160d: pxor xmm0, xmm3    -> xmm3 is constant 0x63 0x63...
# So S(x) = (27 * x) & 0xff ^ 0x63. Exactly as we derived!

print("S-box SSE confirmed: 27*x ^ 0x63")
