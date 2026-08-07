import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem = list(words16) + [0] * (65536 - len(words16))

# Let's track the permutation mapping of memory cells [264..264+3200]
# Initial state of memory: bitmap is at indices 264..3463.
# We want to find the position mapping:
# pos[k] = memory index that holds the k-th original element.

pc = 3
steps = 0

# pos_map maps current memory index -> set/history or origin index
# Initially, each index i holds origin i
pos_map = list(range(len(mem)))

history_swaps = []

while pc < len(mem) and pc != 65535:
    if pc == 6:
        # Before each iteration, record current x (mem[258]), y (mem[259]), src_addr = 264 + y*80 + x
        # Wait, at PC 6:
        # x = mem[258], y = mem[259]
        # target cell = 264 + y*80 + x
        pass
        
    if pc == 96:
        # At PC 96, a move/write to mem[97] happens.
        # Wait! PC 96 is: subleq mem[254], mem[mem[97]], jmp 99
        # Which adds 2 to mem[mem[97]].
        # And PC 135 is: subleq mem[1], mem[mem[90]], jmp 138
        # Which subtracts 1 from mem[mem[90]].
        # This was transferring a bit from mem[90] to mem[97].
        # In a random walk scramble, notice:
        # cell_dst = mem[97], cell_src = mem[90].
        src_cell = mem[90]
        dst_cell = mem[97]
        if src_cell != dst_cell:
            history_swaps.append((src_cell, dst_cell))
            
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    val_a = mem[a] if a < len(mem) else 0
    val_b = mem[b] if b < len(mem) else 0
    
    new_b_u = (val_b - val_a) & 0xffff
    new_b_s = new_b_u if new_b_u < 32768 else new_b_u - 65536
    
    mem[b] = new_b_u
    
    if new_b_s <= 0:
        pc = c
    else:
        pc += 3
        
    steps += 1

print(f"Total steps: {steps}, Total swaps recorded: {len(history_swaps)}")
