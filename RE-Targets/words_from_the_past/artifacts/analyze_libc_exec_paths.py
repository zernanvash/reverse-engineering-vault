#!/usr/bin/env python3
"""Locate supplied-libc instructions that reference /bin/sh or execve/system."""

from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86 import X86_OP_IMM, X86_OP_MEM, X86_REG_RIP
from pwn import ELF


LIBC_PATH = (
    "/home/kaizo/challenges/pwn/cyber-apocalypse-ctf/"
    "words_from_the_past/glibc/libc.so.6"
)


def main():
    libc = ELF(LIBC_PATH, checksec=False)
    binsh = next(libc.search(b"/bin/sh\x00"))
    targets = {
        "binsh": binsh,
        "system": libc.sym["system"],
        "execve": libc.sym["execve"],
    }
    print({name: hex(value) for name, value in targets.items()})

    md = Cs(CS_ARCH_X86, CS_MODE_64)
    md.detail = True
    for segment in libc.executable_segments:
        base = segment.header.p_vaddr
        data = segment.data()
        for insn in md.disasm(data, base):
            references = []
            for operand in insn.operands:
                if operand.type == X86_OP_MEM and operand.mem.base == X86_REG_RIP:
                    destination = insn.address + insn.size + operand.mem.disp
                    for name, target in targets.items():
                        if destination == target:
                            references.append(name)
                elif operand.type == X86_OP_IMM:
                    for name, target in targets.items():
                        if operand.imm == target:
                            references.append(name)
            if references:
                print(
                    f"{insn.address:#x}: {insn.mnemonic} {insn.op_str}"
                    f" -> {','.join(references)}"
                )


if __name__ == "__main__":
    main()
