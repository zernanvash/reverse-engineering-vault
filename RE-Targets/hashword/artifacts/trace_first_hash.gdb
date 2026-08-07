set pagination off
set confirm off
set debuginfod enabled off
break *0x52c040
commands
  silent
  printf "HASH_INPUT ptr=%p len=%llu cap=%llu\n", $rax, $rbx, $rcx
  x/64bx $rax
  quit
end
run
