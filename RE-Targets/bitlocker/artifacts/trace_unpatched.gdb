file /home/kaizo/kapersky/rev/bitlocker/biblocker_5d741069dd2afdda
set args AAAAAAAAAAAAAAAAAAAA
handle SIGSEGV pass noprint nostop

b check_tracer
commands
  finish
  set $eax = 0
  continue
end

b main
commands
  set $ebp = 2
  set $eax = 0
  b *main+107
  continue
end

run
x/16bx $rsp
quit
