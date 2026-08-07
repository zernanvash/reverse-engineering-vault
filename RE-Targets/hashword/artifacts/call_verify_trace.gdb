set pagination off
set confirm off
set debuginfod enabled off
break *0x52c580
run
set {char}0x764e00 = 0x74
set {char}0x764e01 = 0x65
set {char}0x764e02 = 0x73
set {char}0x764e03 = 0x74
set {char}0x764e04 = 0x74
set {char}0x764e05 = 0x74
set $rax = 0x764e00
set $rbx = 6
set $rcx = 0
set $rdi = 1
set $rsi = 1
break *0x52c040
commands
  silent
  printf "HASH_INPUT ptr=%p len=%llu cap=%llu\n", $rax, $rbx, $rcx
  x/32bx $rax
  quit
end
jump *0x52c2c0
