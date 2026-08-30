#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>

typedef void (__attribute__((ms_abi)) *func_1n_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);
typedef void (__attribute__((ms_abi)) *func_i5_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);
typedef void (__attribute__((ms_abi)) *func_th3_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);
typedef void (__attribute__((ms_abi)) *func_fl4g_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);
typedef void (__attribute__((ms_abi)) *func_d4rk_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);
typedef void (__attribute__((ms_abi)) *func_h1dden_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);

func_1n_t func_1n;
func_i5_t func_i5;
func_th3_t func_th3_;
func_fl4g_t func_fl4g;
func_d4rk_t func_d4rk;
func_h1dden_t func_h1dden;

uint32_t ror(uint32_t val, uint32_t bits) {
    bits &= 31;
    return (val >> bits) | (val << (32 - bits));
}

uint32_t rol(uint32_t val, uint32_t bits) {
    bits &= 31;
    return (val << bits) | (val >> (32 - bits));
}

uint32_t run_iteration(int i, uint32_t val, uint32_t *r2_ref, void **mem_ptr) {
    uint32_t r0 = val;
    uint32_t r1 = i;
    uint32_t r2 = *r2_ref;
    uint32_t r3, r4, r5;
    
    func_1n(mem_ptr, &r0, &r1, &r2);
    r3 = r1 * r2;
    func_i5(mem_ptr, &r0, &r1, &r2);
    r3 = r3 + r2;
    r0 = r0 ^ r3;
    
    for (int j = 0; j < 8; j++) {
        uint32_t *memory = *mem_ptr;
        uint32_t r3_inner = r1 * memory[1536 / 4];
        
        func_th3_(mem_ptr, &r0, &r1, &r2);
        r4 = j * r2;
        r3_inner = r3_inner + r4;
        
        func_fl4g(mem_ptr, &r0, &r1, &r2);
        r3_inner = r3_inner + r2;
        r0 = r0 + r3_inner;
        
        r0 = rol(r0, r1 * 3 + j + 5);
        
        int r6;
        if (j == 5 || j == 6 || j == 7) {
            r6 = j - 4;
        } else {
            r6 = j + 1;
        }
        r0 = r0 ^ (r0 >> (r6 & 31));
        
        r2 = 386786154;
        func_d4rk(mem_ptr, &r0, &r1, &r2);
        
        r4 = (r0 & r2) << 1;
        r5 = (r0 & -1431655766) >> 1;
        r0 = r4 ^ r5;
        
        r0 = r0 * 5;
        r0 = r0 + j * 7;
        r0 = r0 + 924427569;
        
        r0 = ror(r0, j * 3 + r1 + 7);
        
        r0 = r0 ^ ((r0 << 5) & 0xF0F0F0F0);
        
        r2 = 1024;
        func_h1dden(mem_ptr, &r0, &r1, &r2);
        
        r4 = j * 286331153;
        r4 = r4 ^ -1640531527;
        r0 = r0 ^ r4;
        
        r5 = (r3_inner >> 27) & 31;
        r0 = rol(r0, r5);
    }
    
    *r2_ref = r2;
    return r0;
}

uint32_t targets[16] = {
    0x264d7b93, 0x5cf34fbc, 0x49b2f699, 0x21842f55,
    0x1e90355e, 0x7e173ee8, 0x2655c670, 0x88d8ca77,
    0x36bb5bce, 0xa3fc037d, 0x2779a2d3, 0xa9939a8a,
    0x9521f3a0, 0xb39edbc9, 0x2fa250ee, 0xfaea1ff2
};

int main() {
    const char *bin_path = "/home/kaizo/reverse-engineering-vault/RE-Targets/cimple/artifacts/CimpleNative_decompressed_sec1.bin";
    FILE *f = fopen(bin_path, "rb");
    if (!f) {
        f = fopen("artifacts/CimpleNative_decompressed_sec1.bin", "rb");
    }
    if (!f) {
        f = fopen("RE-Targets/cimple/artifacts/CimpleNative_decompressed_sec1.bin", "rb");
    }
    if (!f) {
        perror("fopen");
        return 1;
    }
    void *base = mmap(NULL, 0x100000, PROT_READ | PROT_WRITE | PROT_EXEC, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (base == MAP_FAILED) {
        perror("mmap");
        return 1;
    }
    fread((char*)base + 0x1000, 1, 0x8000, f);
    fclose(f);
    
    // Set up export pointers
    func_1n = (func_1n_t)((char*)base + 0x1a80);
    func_i5 = (func_i5_t)((char*)base + 0x1870);
    func_th3_ = (func_th3_t)((char*)base + 0x1440);
    func_fl4g = (func_fl4g_t)((char*)base + 0x17c0);
    func_d4rk = (func_d4rk_t)((char*)base + 0x1c90);
    func_h1dden = (func_h1dden_t)((char*)base + 0x1920);
    
    // Set up memory array
    uint32_t memory[0x10000 / 4] = {0};
    memory[1536 / 4] = 9728 ^ 0x9A20FF67; // 0x9A20D967
    memory[1552 / 4] = -1665386388; // 0x9CBB22EC
    memory[1568 / 4] = -1489153880; // 0xa73b70a8
    void *mem_ptr = memory;
    
    // Solve flag
    char flag[49] = {0};
    uint32_t r2_state = 4; // Starts at 4
    
    printf("Starting brute-force solve...\n");
    fflush(stdout);
    
    for (int i = 0; i < 16; i++) {
        uint32_t target = targets[i];
        uint32_t found_val = 0;
        int found = 0;
        
        // Fast-path ASCII brute-force
        for (int c0 = 0x20; c0 <= 0x7e && !found; c0++) {
            for (int c1 = 0x20; c1 <= 0x7e && !found; c1++) {
                for (int c2 = 0x20; c2 <= 0x7e && !found; c2++) {
                    uint32_t val = c0 | (c1 << 8) | (c2 << 16);
                    uint32_t r2_temp = r2_state;
                    uint32_t res = run_iteration(i, val, &r2_temp, &mem_ptr);
                    if (res == target) {
                        found_val = val;
                        r2_state = r2_temp;
                        found = 1;
                    }
                }
            }
        }

        // Full 24-bit fallback
        if (!found) {
            printf("Block %d: ASCII fast-path missed, trying full 24-bit search...\n", i);
            fflush(stdout);
            for (uint32_t val = 0; val <= 0xffffff; val++) {
                if ((val & 0xffffff) == 0x800000) {
                    printf("Block %d: 50%% through 24-bit search (0x800000)...\n", i);
                    fflush(stdout);
                }
                uint32_t r2_temp = r2_state;
                uint32_t res = run_iteration(i, val, &r2_temp, &mem_ptr);
                if (res == target) {
                    found_val = val;
                    r2_state = r2_temp;
                    found = 1;
                    break;
                }
            }
        }
        
        if (found) {
            flag[i*3] = (found_val & 0xFF);
            flag[i*3 + 1] = ((found_val >> 8) & 0xFF);
            flag[i*3 + 2] = ((found_val >> 16) & 0xFF);
            printf("Solved block %d: '%c%c%c' (value: 0x%06x, next r2: 0x%08x)\n", 
                   i, flag[i*3], flag[i*3+1], flag[i*3+2], found_val, r2_state);
            fflush(stdout);
        } else {
            printf("Failed to solve block %d!\n", i);
            fflush(stdout);
            return 1;
        }
    }
    
    printf("FULL FLAG: %s\n", flag);
    fflush(stdout);
    return 0;
}
