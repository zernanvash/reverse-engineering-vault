
set pagination off
set confirm off
file /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine
set exec-wrapper /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2 --library-path /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc

# Disassemble main to find exact offsets of scanf calls
b main
run
disass main
quit
