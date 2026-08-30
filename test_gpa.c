
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>

typedef void* (__attribute__((ms_abi)) *custom_gpa_t)(void *module, const char *name);

int main() {
    FILE *f = fopen("RE-Targets/cimple/artifacts/CimpleNative_decompressed_sec1.bin", "rb");
    if (!f) {
        perror("fopen");
        return 1;
    }
    
    // Allocate 1MB executable memory mapping
    void *base = mmap(NULL, 0x100000, PROT_READ | PROT_WRITE | PROT_EXEC, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (base == MAP_FAILED) {
        perror("mmap");
        return 1;
    }
    
    // Read decompressed Section 1 into base + 0x1000 (since Section 1 starts at RVA 0x1000!)
    fread((char*)base + 0x1000, 1, 0x8000, f);
    fclose(f);
    
    // Load BfyPYgNCok.bin (CimpleNative.dll on disk) to read Section 2 and 3!
    // Since Section 3 (.rsrc) starts at 0xb000, we map it to base + 0xb000!
    FILE *f2 = fopen("RE-Targets/cimple/artifacts/BfyPYgNCok.bin", "rb");
    // Get PE headers and sections
    fseek(f2, 0, SEEK_END);
    long sz = ftell(f2);
    fseek(f2, 0, SEEK_SET);
    char *pe = malloc(sz);
    fread(pe, 1, sz, f2);
    fclose(f2);
    
    // We copy Section 3 (.rsrc) RVA 0xb000, size 1536 from disk PE file
    // Let's find Section 3 offset in disk PE
    // Section 3 raw offset is 0x1400, size 1536
    memcpy((char*)base + 0xb000, pe + 0x1400, 1536);
    
    // Copy PE headers (RVA 0 to 0x1000)
    memcpy(base, pe, 0x1000);
    
    // Setup ModuleInfo struct
    // Struct layout from MemoryModule:
    // headers (base + offset?)
    // codeBase (base)
    // nameExportsTable (GCHandle, not used if we call custom_gpa directly!)
    // Wait, custom_gpa (Rva 0x41b4) expects:
    // arg0 = ModuleInfo pointer (which contains codeBase at offset 8, headers at offset 16, etc.)
    // Let's verify ModuleInfo layout:
    // In MemoryModule.cs:
    // struct ModuleInfo {
    //     IntPtr codeBase; // offset 0 (wait, is it offset 0 or 8?)
    //     IntPtr headers;  // offset 8
    //     ...
    // }
    // Let's allocate a buffer for ModuleInfo
    void *mod_info = calloc(1, 200);
    // In Rva 0x41b4:
    // 0xc: ldarg.0 -> ModuleInfo pointer
    // 0xf: ldfld codeBase (offset 0 or 8?)
    // Let's check:
    // 0xe: ldloc.0
    // 0xf: ldfld codeBase
    // 0x14: stloc.1
    // Let's set both offset 0 and 8 to base!
    ((void**)mod_info)[0] = base; // codeBase
    ((void**)mod_info)[1] = base; // headers or codeBase?
    ((void**)mod_info)[2] = base; // headers or codeBase?
    ((void**)mod_info)[3] = (char*)base + 0xb3b8; // nameExportsTable?
    
    // Custom GPA Rva is 0x41b4
    custom_gpa_t custom_gpa = (custom_gpa_t)((char*)base + 0x41b4);
    
    // Test resolve
    printf("Resolving __h1dden...\n");
    void *p1 = custom_gpa(mod_info, "__h1dden");
    printf("__h1dden pointer: %p (RVA: %tx)\n", p1, p1 ? (char*)p1 - (char*)base : 0);
    
    printf("Resolving 27D0C803...\n");
    void *p2 = custom_gpa(mod_info, "27D0C803");
    printf("27D0C803 pointer: %p (RVA: %tx)\n", p2, p2 ? (char*)p2 - (char*)base : 0);
    
    return 0;
}
