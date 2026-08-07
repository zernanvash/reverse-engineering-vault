
set pagination off
set confirm off
file /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine
set exec-wrapper /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2 --library-path /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc

# break main relative using entry symbol or main
b main
run

echo === BEFORE SCANF 1 ===\n
x/28gx &_IO_2_1_stdout_

b *main+108
continue

echo === AFTER SCANF 1 (BEFORE PRINTF 2) ===\n
x/28gx &_IO_2_1_stdout_

quit
