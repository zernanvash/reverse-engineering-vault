import subprocess

gdb_script = """
set pagination off
set confirm off
file /home/kaizo/challenges/pwn/cyber-apocalypse-ctf/emptiness_machine/glibc/libc.so.6
info types _IO
ptype /o struct _IO_FILE_complete
quit
"""

with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/gdb_cmd.gdb', 'w') as f:
    f.write(gdb_script)

res = subprocess.run(
    ["gdb", "-q", "-batch", "-x", "/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/gdb_cmd.gdb"],
    capture_output=True,
    text=True
)

with open('/home/kaizo/reverse-engineering-vault/RE-Targets/the_emptiness_machine/artifacts/gdb_trace.txt', 'w') as f:
    f.write(res.stdout + "\n" + res.stderr)

print(res.stdout)
