#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MEM_SIZE 0x2000000

int main(int argc, char** argv) {
    if (argc < 2) return 1;

    FILE* f = fopen(argv[1], "rb");
    if (!f) return 1;

    fseek(f, 0, SEEK_END);
    int flen = ftell(f) / 4;
    fseek(f, 0, SEEK_SET);

    int max_size = flen > MEM_SIZE ? flen : MEM_SIZE;
    int* mem = calloc(max_size, sizeof(int));
    fread(mem, sizeof(int), flen, f);
    fclose(f);

    int pc = 0;
    long long steps = 0;

    printf("Starting trace from flen=%d\n", flen);

    while (pc >= 0 && pc + 2 < max_size && steps < 1000) {
        int a = mem[pc];
        int b = mem[pc + 1];
        int c = mem[pc + 2];
        
        printf("Step %5lld | PC %4d | subleq mem[%d] (%d), mem[%d] (%d), jmp %d\n",
               steps, pc, a, (a>=0&&a<max_size)?mem[a]:-999, b, (b>=0&&b<max_size)?mem[b]:-999, c);

        if (a < 0 || b < 0 || a >= max_size || b >= max_size) {
            printf("HALT out of bounds\n");
            break;
        }

        mem[b] -= mem[a];
        if (mem[b] > 0) pc += 3;
        else pc = c;

        steps++;
    }

    printf("Finished after %lld steps. PC = %d\n", steps, pc);
    free(mem);
    return 0;
}
