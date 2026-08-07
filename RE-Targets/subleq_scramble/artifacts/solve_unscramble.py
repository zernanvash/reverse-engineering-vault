import struct

DUMP_PATH = "/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq"

with open(DUMP_PATH, "rb") as f:
    raw = f.read()

words16 = struct.unpack(f"<{len(raw)//2}H", raw)
mem_init = list(words16) + [0] * (65536 - len(words16))

# Step 1: Record all memory swaps during forward execution
mem = list(mem_init)
pc = 3
steps = 0

# Store swaps as (idx_a, idx_b)
swaps = []

while pc < len(mem) and pc != 65535:
    a, b, c = mem[pc], mem[pc+1], mem[pc+2]
    
    # We want to record when a swap happens.
    # In the loop:
    # PC 96: subleq mem[254], mem[dst_ptr], jmp 99  (mem[dst_ptr] becomes 2)
    # PC 135: subleq mem[1], mem[src_ptr], jmp 138 (mem[src_ptr] becomes 0)
    # PC 147: subleq mem[255], mem[256], jmp 150 (mem[256] becomes -1 = 65535)
    # PC 153: subleq mem[252], mem[255], jmp 156 (mem[255] becomes 0)
    # But wait, how were the cell values actually exchanged?
    # Before loop, mem[src_ptr] was 1, mem[dst_ptr] was 0.
    # After loop, mem[src_ptr] becomes 0, mem[dst_ptr] becomes 1!
    # That means the bit/1 value moved from src_ptr to dst_ptr!
    if pc == 96:
        src_ptr = mem[90]
        dst_ptr = mem[97]
        # Record the transfer from src_ptr to dst_ptr
        swaps.append((src_ptr, dst_ptr))
        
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

print(f"Recorded {len(swaps)} transfers.")
print("First 10 transfers:")
for s in swaps[:10]:
    print(f"  src={s[0]} -> dst={s[1]}")

