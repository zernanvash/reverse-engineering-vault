#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>

// MS x64 ABI function pointer type
typedef void (__attribute__((ms_abi)) *native_fn_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);

native_fn_t func_1n;   // 0x1a80 (Slot 0: 1024)
native_fn_t func_i5;   // 0x1870 (Slot 1: 1033)
native_fn_t func_th3;  // 0x1be0 (Slot 2: 1042)
native_fn_t func_d4rk; // 0x1c90 (Slot 3: 1051)
native_fn_t func_fl4g; // 0x17c0 (Slot 4: 1060)
native_fn_t func_th3_; // 0x1440 (Slot 5: 1069)
native_fn_t func_h1dden; // 0x1920 (Slot 6: 1078)

static inline uint32_t ror(uint32_t val, uint32_t bits) {
    bits &= 31;
    return (val >> bits) | (val << ((32 - bits) & 31));
}

static inline uint32_t rol(uint32_t val, uint32_t bits) {
    bits &= 31;
    return (val << bits) | (val >> ((32 - bits) & 31));
}

uint32_t run_iteration(int block_idx, uint32_t val, uint32_t mem_1536, void **mem_ptr) {
    uint32_t r0 = val;
    uint32_t r1 = block_idx;
    uint32_t r2 = 0;
    uint32_t r3, r4, r5, r6;
    
    // Slot 1 (1033): func_i5
    func_i5(mem_ptr, &r0, &r1, &r2);
    r3 = r1 * r2;
    
    // Slot 2 (1042): func_th3
    func_th3(mem_ptr, &r0, &r1, &r2);
    r3 = r3 + r2;
    r0 = r0 ^ r3;
    
    for (int j = 0; j < 8; j++) {
        r3 = r1 * mem_1536;
        
        // Slot 4 (1060): func_fl4g
        func_fl4g(mem_ptr, &r0, &r1, &r2);
        r4 = j * r2;
        r3 = r3 + r4;
        
        // Slot 6 (1078): func_h1dden
        r2 = 1408407599; // 0x53F2982F
        func_h1dden(mem_ptr, &r0, &r1, &r2);
        r3 = r3 + r2;
        r0 = r0 + r3;
        
        r0 = rol(r0, 3 * r1 + j + 5);
        
        if (j == 5 || j == 6 || j == 7) {
            r6 = j - 4;
        } else {
            r6 = j + 1;
        }
        r4 = r0 >> (r6 & 31);
        r0 = r0 ^ r4;
        
        // Slot 5 (1069): func_th3_
        r2 = 386786154; // 0x170DE36A
        func_th3_(mem_ptr, &r0, &r1, &r2);
        
        r4 = (r0 & r2) << 1;
        r5 = (r0 & 0xAAAAAAAA) >> 1;
        r0 = r4 ^ r5;
        
        r0 = r0 * 5;
        r0 = r0 + j * 7;
        r0 = r0 + 924427569;
        
        r0 = ror(r0, 3 * j + r1 + 7);
        
        r4 = (r0 << 5) & 0xF0F0F0F0;
        r0 = r0 ^ r4;
        
        // Slot 0 (1024): func_1n
        r2 = 1024;
        func_1n(mem_ptr, &r0, &r1, &r2);
        
        r4 = (j * 286331153) ^ (uint32_t)(-1640531527);
        r0 = r0 ^ r4;
        
        r5 = (r3 >> 27) & 31;
        r0 = rol(r0, r5);
    }
    
    return r0;
}

uint32_t targets[16] = {
    0x264d7b93, 0x5cf34fbc, 0x49b2f699, 0x21842f55,
    0x1e90355e, 0x7e173ee8, 0x2655c670, 0x88d8ca77,
    0x36bb5bce, 0xa3fc037d, 0x2779a2d3, 0xa9939a8a,
    0x9521f3a0, 0xb39edbc9, 0x2fa250ee, 0xfaea1ff2
};

int main() {
    const char *bin_path = "RE-Targets/cimple/artifacts/CimpleNative_decompressed_sec1.bin";
    FILE *f = fopen(bin_path, "rb");
    if (!f) {
        perror("fopen native");
        return 1;
    }
    void *base = mmap(NULL, 0x100000, PROT_READ | PROT_WRITE | PROT_EXEC, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (base == MAP_FAILED) {
        perror("mmap");
        return 1;
    }
    if (fread((char*)base + 0x1000, 1, 0x8000, f) <= 0) {
        perror("fread native");
        return 1;
    }
    fclose(f);
    
    // Set up export pointers
    func_1n = (native_fn_t)((char*)base + 0x1a80);
    func_i5 = (native_fn_t)((char*)base + 0x1870);
    func_th3 = (native_fn_t)((char*)base + 0x1be0);
    func_d4rk = (native_fn_t)((char*)base + 0x1c90);
    func_fl4g = (native_fn_t)((char*)base + 0x17c0);
    func_th3_ = (native_fn_t)((char*)base + 0x1440);
    func_h1dden = (native_fn_t)((char*)base + 0x1920);
    
    // Load initialized VM memory
    const char *mem_path = "RE-Targets/cimple/artifacts/vm_init_memory.bin";
    FILE *fm = fopen(mem_path, "rb");
    if (!fm) {
        perror("fopen mem");
        return 1;
    }
    uint8_t *vm_memory = calloc(1, 0x100000);
    if (fread(vm_memory, 1, 0x100000, fm) != 0x100000) {
        perror("fread mem");
        return 1;
    }
    fclose(fm);
    
    void *mem_ptr = vm_memory;
    uint32_t mem_1536 = *(uint32_t*)(vm_memory + 1536);
    printf("Loaded VM memory: mem[1536] = 0x%08x, mem[1552] = 0x%08x, mem[1568] = 0x%08x\n", 
           mem_1536, *(uint32_t*)(vm_memory + 1552), *(uint32_t*)(vm_memory + 1568));
    
    char flag[49] = {0};
    printf("Starting fast brute-force for 16 blocks...\n");
    fflush(stdout);
    
    for (int i = 0; i < 16; i++) {
        uint32_t target = targets[i];
        uint32_t found_val = 0;
        int found = 0;
        
        // Fast printable ASCII search (space to ~)
        for (int c0 = 0x20; c0 <= 0x7e && !found; c0++) {
            for (int c1 = 0x20; c1 <= 0x7e && !found; c1++) {
                for (int c2 = 0x20; c2 <= 0x7e && !found; c2++) {
                    uint32_t val = c0 | (c1 << 8) | (c2 << 16);
                    uint32_t res = run_iteration(i, val, mem_1536, &mem_ptr);
                    if (res == target) {
                        found_val = val;
                        found = 1;
                    }
                }
            }
        }
        
        // Full 24-bit fallback if needed
        if (!found) {
            printf("Block %d: full 24-bit fallback...\n", i);
            fflush(stdout);
            for (uint32_t val = 0; val <= 0xffffff; val++) {
                uint32_t res = run_iteration(i, val, mem_1536, &mem_ptr);
                if (res == target) {
                    found_val = val;
                    found = 1;
                    break;
                }
            }
        }
        
        if (found) {
            flag[i*3] = (found_val & 0xFF);
            flag[i*3 + 1] = ((found_val >> 8) & 0xFF);
            flag[i*3 + 2] = ((found_val >> 16) & 0xFF);
            printf("Solved block %2d: '%c%c%c' (0x%06x)\n", 
                   i, flag[i*3], flag[i*3+1], flag[i*3+2], found_val);
            fflush(stdout);
        } else {
            printf("Failed to solve block %d!\n", i);
            return 1;
        }
    }
    
    printf("\n========================================\n");
    printf("FLAG: %s\n", flag);
    printf("========================================\n");
    
    FILE *fflag = fopen("RE-Targets/cimple/artifacts/flag.txt", "w");
    if (fflag) {
        fprintf(fflag, "%s\n", flag);
        fclose(fflag);
    }
    return 0;
}
