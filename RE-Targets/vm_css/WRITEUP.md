# vm.html — A Beginner-Friendly Writeup

## The answer

The secret password is:

```text
2QY90H6F
```

The final flag is:

```text
gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}
```

## What was this challenge?

The challenge gave us a file named `vm.html`. An HTML file is normally a web page, but this one was very unusual: it used CSS to pretend to be a tiny old computer.

CSS is usually responsible for colors, fonts, and page layouts. Here, it was also acting like an Intel 8086 processor. That is a type of computer chip from a long time ago.

Think of the web page as a toy computer built from an enormous pile of LEGO bricks. The bricks look like ordinary page styles, but together they can follow real computer instructions.

## Step 1: Finding the hidden program

The page stored each byte of the toy computer's memory in CSS. A byte is just a small number from 0 to 255.

The memory entries looked like this:

```css
@property --m256 {
  initial-value: 86;
}
```

Here, `m256` means memory box number 256, and `86` is the number kept in that box.

We wrote a small Python tool that collected these numbered boxes in order. This rebuilt the hidden program as `memory.bin`.

The page declares 1,536 ordinary memory boxes, covering addresses `0x0000` through `0x05ff`. Addresses are often written in hexadecimal, or “hex,” because hex makes groups of computer bits easier to read. The prefix `0x` simply tells us that a number is written in hex.

The most important parts of this memory were:

| Address | What lives there |
|---|---|
| `0x0100` | First instruction of the hidden program |
| `0x02e0–0x0336` | Messages and flag pieces |
| `0x0338–0x0341` | Addresses of the VM's special input/output helpers |
| `0x05f8` | Initial top of the program's stack |

The page also defines special addresses outside normal memory. They behave like buttons connected to the toy computer:

| Special address | Job |
|---|---|
| `0x2000` | Print one character |
| `0x2002` | Print four bytes |
| `0x2004` | Print eight bytes |
| `0x2006` | Read one keyboard character |
| `0x2100` | Show or hide a keyboard layout |

This idea is called **memory-mapped input/output**. Imagine that most numbered lockers hold data, but a few magic lockers control the screen and keyboard when they are opened.

### Why the program starts at `0x0100`

The CSS sets the instruction pointer, or `IP`, to decimal 256:

```css
@property --IP {
  initial-value: 256;
}
```

Decimal 256 is hex `0x0100`. The instruction pointer is like a bookmark telling the processor which instruction to read next. That gave us the correct starting point for disassembly.

### How two-byte addresses are stored

The 8086 uses **little-endian** order. This means it stores the smaller half of a multi-byte number first.

For example, the address `0x2004` appears in memory as:

```text
04 20
```

It looks backward to a person, but it is normal for an x86 processor. Recognizing this helped us identify the pointers to the print and input helpers.

Before doing that, the tool checked the original file's SHA-256:

```text
7fdd942d0aeece84911a01a3ca1f78d3400a8cc0090b5c9189d5a556bb29542c
```

A SHA-256 is like a very precise fingerprint for a file. Matching fingerprints told us we were studying the correct, unchanged challenge.

## Step 2: Reading the program's messages

The rebuilt memory contained several pieces of readable text:

```text
guess the password:
congrats
gaslight
CTF{ch3c
k_0ut_ly
ra-horse
!!_
nope :(
```

At first, it looked as if we could simply join some pieces and get this:

```text
gaslightCTF{ch3ck_0ut_lyra-horse}
```

That answer was tempting, but it was incomplete.

## Step 3: Catching the missing part

We turned the hidden program bytes into readable 8086 instructions. This is called disassembly.

The winning part of the program prints these pieces in order:

1. `gaslight`
2. `CTF{ch3c`
3. `k_0ut_ly`
4. `ra-horse`
5. `!!_`
6. The password typed by the player
7. `}`

So the real shape of the flag was:

```text
gaslightCTF{ch3ck_0ut_lyra-horse!!_<password>}
```

This is an important reversing lesson: finding readable words is not enough. We must also check how the program uses them.

### Reading one real instruction sequence

Here is part of the success path, simplified from the disassembly:

```asm
mov  $0x30a, %ax     ; AX now points at "gaslight"
push %ax             ; place that address where the helper can find it
call *0x33c          ; call the eight-byte printing helper
```

The comments after `;` are explanations we added. The processor does three small jobs:

1. Remember where the word `gaslight` lives.
2. Put that address on the stack.
3. Ask the eight-byte writer to print it.

Similar groups print the other flag pieces. The especially important group was:

```asm
lea  -0xa(%bp), %ax  ; find the player's eight-byte input buffer
push %ax
call *0x33c          ; print those eight bytes
```

This proved that the player's password appears inside the final flag.

## Step 4: Solving the password puzzle

The program kept the password in eight little boxes, which we named `x0` through `x7`:

```text
x0 x1 x2 x3 x4 x5 x6 x7
```

It then performed 22 checks. Some examples were:

```text
x6 XOR x2 must equal 0x6f
x3 OR  x7 must equal 0x7f
x1 AND x5 must equal 0x40
x4 XOR x0 must equal 0x02
```

`AND`, `OR`, and `XOR` may sound scary, but they are just rules for comparing on/off switches inside numbers:

- `AND` keeps a switch on only when both numbers have it on.
- `OR` keeps a switch on when either number has it on.
- `XOR` keeps a switch on when the two numbers are different.

Doing 22 switch puzzles by hand would be slow, so we used a tool called Z3. Z3 is like a super-powered Sudoku solver: we give it all the rules, and it finds values that obey every rule at once.

Each password character was modeled as an 8-bit value, matching the real program. We did not tell Z3 that the answer had to use normal keyboard characters. The program's own rules were enough.

Z3 found exactly one answer:

```text
Hex:   32 51 59 39 30 48 36 46
ASCII: 2  Q  Y  9  0  H  6  F
```

Therefore, the password was:

```text
2QY90H6F
```

## Step 5: Checking our work

A solver can contain mistakes, so we did not trust its answer immediately.

We also wrote a separate checker. It placed `2QY90H6F` into the same eight boxes and repeated all 22 tests in the same order as the 8086 program.

Every test passed.

The program's success message then became:

```text
congrats!
gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}
```

The solver also searched for more answers and found none. That proved the password was unique under the program's rules.

## Tools you can use to read this VM

There is no single perfect tool for this challenge. A useful workflow is to peel it apart in layers: read the HTML, extract the memory, view raw bytes, and finally disassemble the 8086 program.

### 1. A text editor or `rg`: inspect the CSS source

The simplest starting point is a text editor with search. Search for `@property --IP`, `@property --m256`, or `initial-value`.

From a terminal:

```bash
rtk rg -n '@property --IP|@property --m256|initial-value' \
  /home/kaizo/gaslight/rev/handout/vm.html
```

This is good for answering questions such as:

- Where does execution begin?
- How is a memory byte represented?
- Which special input/output addresses does the page describe?

It is not good for reading hundreds of machine instructions by hand.

### 2. The saved Python extractor: turn CSS into real bytes

The easiest tool for this exact challenge is the extractor created during the solve:

```bash
source /home/kaizo/reversing-env/bin/activate
rtk python3 RE-Targets/vm_css/artifacts/extract_memory.py
```

It performs four safety and conversion jobs:

1. Checks the original HTML fingerprint.
2. Finds every CSS memory property named `--m<number>`.
3. Checks that all ordinary memory cells exist and contain valid byte values.
4. Writes the ordered bytes to `artifacts/memory.bin`.

This gives normal reversing tools something they understand. It is much easier to study a 1,536-byte binary file than thousands of CSS declarations.

### 3. `xxd`: look at the raw bytes

`xxd` displays bytes on the left and readable characters on the right:

```bash
rtk xxd -g 1 -s 0x100 -l 128 RE-Targets/vm_css/artifacts/memory.bin
```

The options mean:

- `-g 1`: show one byte at a time.
- `-s 0x100`: start at the program entry point.
- `-l 128`: show 128 bytes.

To look directly at the message area:

```bash
rtk xxd -g 1 -s 0x2e0 -l 96 RE-Targets/vm_css/artifacts/memory.bin
```

Use `xxd` when you care about exact addresses and byte values. It does not explain what machine instructions do.

### 4. `strings`: quickly find readable clues

The standard `strings` tool scans a binary for printable text:

```bash
rtk strings -a -t x -n 4 RE-Targets/vm_css/artifacts/memory.bin
```

The useful options are:

- `-a`: scan the whole file.
- `-t x`: print each string's location in hex.
- `-n 4`: keep strings at least four characters long.

This quickly reveals the prompt, `congrats`, `nope :(`, and pieces of the flag. Remember the mistake from Approach 01: strings provide clues, but control flow decides how those clues are joined.

### 5. GNU `objdump`: read the 8086 instructions

`objdump` was the main disassembler used for this solve, and it is installed locally.

```bash
rtk objdump -D \
  -b binary \
  -m i8086 \
  --adjust-vma=0 \
  RE-Targets/vm_css/artifacts/memory.bin
```

Here is what the options say:

- `-D`: disassemble the entire image.
- `-b binary`: this is a raw memory image, not an ELF or PE program.
- `-m i8086`: decode the bytes as Intel 8086 instructions.
- `--adjust-vma=0`: make displayed addresses match the VM's memory addresses.

To save the output:

```bash
rtk objdump -D -b binary -m i8086 --adjust-vma=0 \
  RE-Targets/vm_css/artifacts/memory.bin \
  > RE-Targets/vm_css/artifacts/disassembly.txt
```

The saved disassembly is already available at `artifacts/disassembly.txt`. The main areas to study are:

| Range | Meaning |
|---|---|
| `0x0100–0x0167` | Print prompt and read keyboard input |
| `0x0168–0x017a` | Check input length |
| `0x017d–0x026c` | Check the password rules |
| `0x026e–0x02d0` | Print success message and flag |
| `0x02d1–0x02de` | Print failure message |
| `0x02df` onward | Data, strings, and helper pointers—not normal code |

Because `objdump -D` tries to decode everything, it will display nonsense instructions after `0x02df`, where the program's text data begins. A disassembler cannot automatically know which bytes are code and which are words. You must use the program's jumps, calls, and string evidence to draw that boundary.

### 6. Ghidra: use a graphical code browser

Ghidra 12.1.2 is available locally at:

```text
/home/kaizo/tools/ghidra_12.1.2_PUBLIC/ghidraRun
```

For this raw memory image:

1. Create a Ghidra project.
2. Import `RE-Targets/vm_css/artifacts/memory.bin`.
3. Choose **Raw Binary** as the file format.
4. Choose a 16-bit little-endian x86/8086 language, commonly shown as `x86:LE:16:Real Mode`.
5. Use image base `0x0000`.
6. Open the imported program in CodeBrowser.
7. Press `G`, enter `0x0100`, and jump to the entry point.
8. If the bytes are still undefined, select the code and press `D` to disassemble.

Useful Ghidra actions include:

- Press `G` to jump to an address such as `0x017d` or `0x026e`.
- Press `L` to give an address a helpful name.
- Press `;` to add a comment.
- Open **Window → Defined Strings** to inspect recognized text.
- Open **Window → Function Graph** to see branches as connected boxes.
- Right-click an address and show references to learn where data is used.

For this tiny raw 8086 image, Ghidra may need more manual guidance than it would for a normal executable. There are no ELF headers, symbols, or function names telling it where everything begins. `objdump` is faster for the first look; Ghidra is nicer for labeling and visually following branches.

### 7. A web browser's developer tools: watch the CSS machine

Because the original artifact is an HTML page, a Chromium-based browser can show the VM running. Developer tools can inspect the `.cpu` element and its changing custom CSS properties, such as the instruction pointer and registers.

This is useful for:

- Watching register values change.
- Seeing whether the instruction pointer reaches the success or failure block.
- Confirming what appears on the virtual screen.

It is less useful for understanding the entire validator because the values change rapidly and the program is spread across many CSS rules. Static extraction and disassembly give a much clearer overview.

Only run unfamiliar web artifacts in an isolated lab profile. This challenge was treated as a legal local CTF artifact.

### 8. Optional alternatives

These are valid choices on systems where they are installed, but they were not required for this solution and are not currently on this workspace's command path:

- **NASM `ndisasm`**: a small command-line disassembler with a 16-bit mode. In an RTK-enabled workspace, a typical command is `rtk ndisasm -b 16 -o 0 memory.bin`.
- **Radare2 or Rizin**: interactive terminal tools for seeking to addresses, viewing strings, and drawing control-flow graphs. Raw 16-bit x86 files require setting the architecture, bitness, and base address explicitly.
- **Capstone**: a disassembly library useful when you want a Python script to decode instructions automatically.
- **IDA Pro**: a graphical disassembler that can also load raw 8086 binaries when the processor, loading address, and entry point are supplied manually.

For a beginner, the clearest path for this challenge is:

```text
HTML/CSS → extract_memory.py → xxd/strings → objdump → Z3 solver
```

Each tool answers a different question:

| Question | Best tool here |
|---|---|
| How is memory hidden in the page? | Text editor or `rg` |
| What exact bytes are at an address? | `xxd` |
| Which readable clues exist? | `strings` |
| What does the CPU execute? | `objdump` or Ghidra |
| Which password satisfies every rule? | Python plus Z3 |

## Reproducing the solution

From the vault root, run:

```bash
source /home/kaizo/reversing-env/bin/activate
rtk python3 RE-Targets/vm_css/artifacts/extract_memory.py
rtk python3 RE-Targets/vm_css/artifacts/solver_02_z3_input_constraints.py
```

The first script rebuilds the toy computer's memory from the CSS. The second solves the password rules, checks every comparison, and rebuilds the final message.

You can also read only the most useful part of the saved disassembly with:

```bash
rtk sed -n '305,442p' RE-Targets/vm_css/artifacts/disassembly.txt
```

That slice covers the length checks, password checks, and success output without dumping the entire memory image.

## What we learned

- A web page can hide a real machine-code program in a very creative way.
- Readable strings can be clues without being the complete answer.
- Disassembly tells us what order the program actually performs its work.
- Z3 can solve many small rules at the same time.
- A candidate answer should always be checked against the original program logic.

Final flag:

```text
gaslightCTF{ch3ck_0ut_lyra-horse!!_2QY90H6F}
```
