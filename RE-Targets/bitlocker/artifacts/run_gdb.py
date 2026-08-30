import gdb

gdb.execute("handle SIGSEGV pass noprint nostop")

def clear_ptrace():
    try:
        addr = int(gdb.parse_and_eval("(long)&ptrace_status"))
        gdb.selected_inferior().write_memory(addr, b'\x00' * 64)
        print(f"Cleared ptrace_status memory at {hex(addr)}")
    except Exception as e:
        print("Failed to clear ptrace_status:", e)

class InitBP(gdb.Breakpoint):
    def __init__(self):
        super().__init__("init")
    def stop(self):
        clear_ptrace()
        return False

class MainCheckBP(gdb.Breakpoint):
    def __init__(self, location):
        super().__init__(location)
    def stop(self):
        gdb.execute("set $ebp = 2")
        gdb.execute("set $eax = 0")
        clear_ptrace()
        return False

class TargetBP(gdb.Breakpoint):
    def __init__(self, location):
        super().__init__(location)
    def stop(self):
        print("=== HIT TARGET BREAKPOINT AT MAIN+107 ===")
        rsp = gdb.parse_and_eval("$rsp")
        mem = gdb.selected_inferior().read_memory(rsp, 16)
        print("RSP BYTES (derived_key XOR X):", bytes(mem).hex())
        
        target_key_addr = gdb.parse_and_eval("(long)&target_key")
        target_key_mem = gdb.selected_inferior().read_memory(target_key_addr, 16)
        print("TARGET_KEY BYTES:", bytes(target_key_mem).hex())
        return True

gdb.execute("file /home/kaizo/kapersky/rev/bitlocker/biblocker_5d741069dd2afdda")
gdb.execute("set args AAAAAAAAAAAAAAAAAAAA")

InitBP()

gdb.execute("starti")
main_addr = int(gdb.parse_and_eval("(long)&main"))
print(f"Main address resolved: {hex(main_addr)}")
MainCheckBP(f"*{hex(main_addr + 43)}")
TargetBP(f"*{hex(main_addr + 107)}")

gdb.execute("continue")
