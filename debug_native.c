#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <sys/mman.h>

typedef void (__attribute__((ms_abi)) *func_h1dden_t)(void **mem, uint32_t *r0, uint32_t *r1, uint32_t *r2);

int main() {
    FILE *f = fopen("RE-Targets/cimple/artifacts/CimpleNative_decompressed_sec1.bin", "rb");
    void *base = mmap(NULL, 0x100000, PROT_READ | PROT_WRITE | PROT_EXEC, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    fread((char*)base + 0x1000, 1, 0x8000, f);
    fclose(f);
    
    func_h1dden_t func_h1dden = (func_h1dden_t)((char*)base + 0x1920);
    
    printf("func_h1dden address: %p\n", func_h1dden);
    printf("Breakpoint address (0x1a5b): %p\n", (char*)base + 0x1a5b);
    printf("Press Enter to run...\n");
    fflush(stdout);
    getchar();
    
    uint32_t r0 = 0x616c66;
    uint32_t r1 = 0;
    uint32_t r2 = 1024;
    uint32_t memory[0x10000 / 4] = {0};
    memory[1568 / 4] = -1489153880;
    void *mem_ptr = memory;
    
    func_h1dden(&mem_ptr, &r0, &r1, &r2);
    printf("r2 after: 0x%x\n", r2);
    fflush(stdout);
    
    return 0;
}
