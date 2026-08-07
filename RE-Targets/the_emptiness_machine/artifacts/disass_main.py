import subprocess

gdb_script = """
set pagination off
set confirm off
file /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/the_emptiness_machine
set exec-wrapper /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/ld-linux-x86-64.so.2 --library-path /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc

# Disassemble main to find exact offsets of scanf calls
b main
run
disass main
quit
"""

with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/disass_main.gdb', 'w') as f:
    f.write(gdb_script)

p = subprocess.Popen(
    ["gdb", "-q", "-batch", "-x", "/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/disass_main.gdb"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

stdout, stderr = p.communicate(input="\n")

with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/disass_main.txt', 'w') as f:
    f.write(stdout + "\n--- STDERR ---\n" + stderr)

print(stdout)
