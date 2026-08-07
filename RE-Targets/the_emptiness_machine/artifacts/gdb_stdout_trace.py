import subprocess

gdb_script = """
set pagination off
set confirm off
file /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine
set exec-wrapper /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2 --library-path /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc

# Break at main
b *main
b *main+92
b *main+108
b *main+147

run

# At main
echo --- AT MAIN ---\\n
p/x *_IO_2_1_stdout_

continue
# At main+92 (after first printf, before first scanf)
echo --- BEFORE FIRST SCANF ---\\n
p/x *_IO_2_1_stdout_

continue
# At main+108 (after first scanf, before second printf)
echo --- AFTER FIRST SCANF ---\\n
p/x *_IO_2_1_stdout_

continue
# At main+147 (before second scanf)
echo --- BEFORE SECOND SCANF ---\\n
p/x *_IO_2_1_stdout_

quit
"""

with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/gdb_stdout.gdb', 'w') as f:
    f.write(gdb_script)
