#!/usr/bin/env python3
"""Drive hashword under GDB until the first SHA-256 input is trapped."""
import os
import pexpect

ROOT = "/home/kaizo/reverse-engineering-vault/RE-Targets/hashword/artifacts"
cmd = (
    "bash -lc 'stty rows 60 cols 220; TERM=xterm gdb -q -batch "
    "/tmp/opencode/hashword_download -x " + ROOT + "/trace_first_hash.gdb'"
)
child = pexpect.spawn(cmd, encoding=None, timeout=30)
with open("/tmp/opencode/hashword_trace_pexpect.log", "wb") as log:
    child.logfile = log
    child.expect(b"]11;?")
    child.send(b"\x1b]11;rgb:0000/0000/0000\x07")
    child.expect(b"solved")
    child.send(b"testtt")
    child.send(b"\r")
    child.expect(pexpect.EOF)
