import gdb

gdb.execute("handle SIGSEGV pass noprint nostop")

def clear_ptrace():
    try:
        addr = int(gdb.parse_and_eval("(long)&ptrace_status"))
        gdb.selected_inferior().write_memory(addr, b'\x00' * 64)
        print(f"Cleared ptrace_status memory at {hex(addr)}")
    except Exception as e:
        print("Failed to clear ptrace_status:", e)

class CheckTracerBP(gdb.Breakpoint):
    def __init__(self, location):
        super().__init__(location, type=gdb.BP_HARDWARE_BREAKPOINT)
    def stop(self):
        clear_ptrace()
        print("Cleared ptrace inside check_tracer!")
        return False

class MainCheckBP(gdb.Breakpoint):
    def __init__(self, location):
        super().__init__(location, type=gdb.BP_HARDWARE_BREAKPOINT)
    def stop(self):
        gdb.execute("set $ebp = 2")
        gdb.execute("set $eax = 0")
        clear_ptrace()
        print("Main check passed. ptrace cleared.")
        return False

class TargetBP(gdb.Breakpoint):
    def __init__(self, location):
        super().__init__(location, type=gdb.BP_HARDWARE_BREAKPOINT)
    def stop(self):
        print("=== HIT TARGET BREAKPOINT AT MAIN+107 ===")
        rsp = gdb.parse_and_eval("$rsp")
        mem = gdb.selected_inferior().read_memory(rsp, 16)
        print("RSP BYTES (derived_key XOR X):", bytes(mem).hex())
        
        target_key_addr = gdb.parse_and_eval("(long)&target_key")
        target_key_mem = gdb.selected_inferior().read_memory(target_key_addr, 16)
        print("TARGET_KEY BYTES:", bytes(target_key_mem).hex())
        
        p_sig = int(gdb.parse_and_eval("(long)p_sigaction"))
        print(f"p_sigaction = {hex(p_sig)}")
        return True

gdb.execute("file /home/kaizo/kapersky/rev/bitlocker/biblocker_5d741069dd2afdda")
gdb.execute("set args AAAAAAAAAAAAAAAAAAAA")

gdb.execute("starti")

check_tracer_addr = int(gdb.parse_and_eval("(long)&check_tracer"))
main_addr = int(gdb.parse_and_eval("(long)&main"))

print(f"check_tracer address: {hex(check_tracer_addr)}")
print(f"main address: {hex(main_addr)}")

# 1. Break after get_tracer_pid inside check_tracer (+17 = 0x11)
CheckTracerBP(f"*{hex(check_tracer_addr + 0x11)}")

# 2. Break after getuid inside main (+43 = 0x2b)
MainCheckBP(f"*{hex(main_addr + 43)}")

# 3. Break at pcmpeqb inside main (+107 = 0x6b)
TargetBP(f"*{hex(main_addr + 107)}")

gdb.execute("continue")
