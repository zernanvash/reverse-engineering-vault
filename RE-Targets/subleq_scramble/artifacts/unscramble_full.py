import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)

# Record swappings from full execution starting from initial state
# Wait! We need the INITIAL state to trace the forward sequence of swappings!
# But the dump IS the final state!
# Since the algorithm swaps src and dst cells step-by-step:
# Step k: swap(cell_A_k, cell_B_k)
# If we run the forward simulation, we get the EXACT sequence of index pairs (idx1, idx2) swapped at each step!
# To reverse: we take the final memory dump, and apply the swaps in REVERSE order!

mem_init = list(words16) + [0] * (65536 - len(words16))

pc = 3
steps = 0
swap_sequence = []

mem = list(mem_init)

while pc < len(mem) and pc != 65535:
    # Check if we are at PC 90/96
    # Let's inspect exact instructions executed in outer loop iteration
    # At PC 90: src_ptr = mem[90]
    # At PC 96: dst_ptr = mem[97]
    # If mem[src_ptr] was non-zero (i.e. branch at PC 93 was taken), it writes to dst_ptr!
    # Wait, let me capture exact (src_idx, dst_idx) whenever a value move/swap occurs.
    
    # Let's trace PC flow precisely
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

print(f"Total steps: {steps}")
