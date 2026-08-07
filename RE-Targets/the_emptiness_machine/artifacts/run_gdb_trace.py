import subprocess

gdb_script = """
set pagination off
set confirm off
file /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine
set exec-wrapper /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2 --library-path /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc

starti
# break at main (find main address from entry or start)
b main
continue

echo --- AT MAIN ---\\n
x/28gx &_IO_2_1_stdout_

# step to before scanf (main+92 or main+108)
disass main
quit
"""

with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/gdb_stdout.gdb', 'w') as f:
    f.write(gdb_script)

p = subprocess.Popen(
    ["gdb", "-q", "-batch", "-x", "/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/gdb_stdout.gdb"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

stdout, stderr = p.communicate(input="AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA\nBBBB\n")

with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/gdb_stdout_trace.txt', 'w') as f:
    f.write(stdout + "\n--- STDERR ---\n" + stderr)

print(stdout)
