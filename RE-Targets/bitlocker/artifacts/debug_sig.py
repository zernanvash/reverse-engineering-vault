import gdb

gdb.execute("handle SIGSEGV pass noprint nostop")

class CheckTracerFinish(gdb.Breakpoint):
    def __init__(self):
        super().__init__("wrap_check_tracer")
    def stop(self):
        p_sigaction = int(gdb.parse_and_eval("(long)p_sigaction"))
        ptrace_val = int(gdb.parse_and_eval("*(int*)((char*)&ptrace_status + 12)"))
        print(f"AFTER check_tracer: p_sigaction = {hex(p_sigaction)}, ptrace_status+12 = {ptrace_val}")
        return False

gdb.execute("file /home/kaizo/kapersky/rev/bitlocker/biblocker_5d741069dd2afdda")
gdb.execute("set args AAAAAAAAAAAAAAAAAAAA")

CheckTracerFinish()

gdb.execute("run")
