file RE-Targets/bitlocker/artifacts/biblocker_patched
set args AAAAAAAAAAAAAAAAAAAA
handle SIGSEGV pass noprint nostop
b *main+43
commands
  set $ebp = 2
  set $eax = 0
  continue
end
b *main+107
run
x/16bx $rsp
quit
