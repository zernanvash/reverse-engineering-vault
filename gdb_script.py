
class BpMain(gdb.Breakpoint):
    def stop(self):
        rax = int(gdb.parse_and_eval(""))
        bp_addr = rax - 0x1920 + 0x1a5b
        print("DYNAMIC_BP:" + hex(bp_addr))
        # Set breakpoint at 0x1a5b
        gdb.Breakpoint(f"*{bp_addr}")
        return False

class BpAt1a5b(gdb.Breakpoint):
    def stop(self):
        # We hit 0x1a5b! Let's print registers
        print("HIT_1A5B")
        rcx = int(gdb.parse_and_eval(""))
        rax = int(gdb.parse_and_eval(""))
        rdx = int(gdb.parse_and_eval(""))
        rsi = int(gdb.parse_and_eval(""))
        r14 = int(gdb.parse_and_eval(""))
        r12 = int(gdb.parse_and_eval(""))
        r13 = int(gdb.parse_and_eval(""))
        print(f"REGISTERS: rcx={hex(rcx)} rax={hex(rax)} rdx={hex(rdx)} rsi={hex(rsi)} r14={hex(r14)} r12={hex(r12)} r13={hex(r13)}")
        return False

# Break on main+302 (where func_h1dden is set and rax has its address)
# Wait, let's just break on main+302
BpMain("*main+302")
