
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <sys/mman.h>

typedef void (__attribute__((ms_abi)) *func_1n_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);

int main() {
    FILE *f = fopen("RE-Targets/cimple/artifacts/CimpleNative_decompressed_sec1.bin", "rb");
    void *base = mmap(NULL, 0x100000, PROT_READ | PROT_WRITE | PROT_EXEC, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    fread((char*)base + 0x1000, 1, 0x8000, f);
    fclose(f);
    
    func_1n_t func_1n = (func_1n_t)((char*)base + 0x1a80);
    
    uint32_t r0 = 0x123456;
    uint32_t r1 = 0;
    uint32_t r2 = 4;
    uint32_t *mem = NULL;
    void *mem_ptr = &mem;
    
    func_1n(&mem_ptr, &r0, &r1, &r2);
    printf("r0 after call: 0x%x\n", r0);
    printf("Expected: 0x%x\n", 0x123456 ^ ((0x123456 >> 4) & 0x0f0f0f0f));
    
    return 0;
}
