# Approach 01 — Recover Original Image via 16-bit SUBLEQ State Rewind

**Slug**: recover_transform_from_dump
**Status**: FAILED
**Confidence**: LOW
**Tier**: 1
**Tools**: Python 3 (16-bit SUBLEQ simulator & BMP encoder)

---

## Technical Summary & Correct Memory Architecture

1. **16-bit Memory Architecture**:
   - The memory dump (`data.subleq`) consists of 6,912 bytes packed as 3,456 little-endian 16-bit unsigned words (`uint16_t`).
   - Interpreting the raw file as 32-bit `int32_t` words was incorrect; each 32-bit integer packed two 16-bit instructions/data items.

2. **Program & Data Structure**:
   - **PC 0..263**: SUBLEQ instruction space, variables, pointers, and bounce counters.
   - **Header State**:
     - `mem[258]`: Current X coordinate (starts at 80).
     - `mem[259]`: Current Y coordinate (starts at 32).
     - `mem[260]`: Remaining iteration counter (starts at 9,999).
     - `mem[261]`: Step delta X (`0x0054` = 84).
     - `mem[262]`: Step delta Y (`0x0026` = 38).
     - `mem[263]`: Base bitmap memory offset (`264` / `0x0108`).
   - **PC 264..3455**: 3,192 packed 16-bit bitmap cells representing an 80x39 binary image.

3. **Transformation Mechanics**:
   - The SUBLEQ program executes a 2D 80x39 random walk with bouncing boundary conditions.
   - When visiting a cell with a pixel bit equal to `1`, it moves/transfers the pixel to the target walk address and decrements counter `mem[260]`.
   - Forward execution starting from `PC = 3` terminates cleanly at step 11,846 when `mem[260]` reaches 9,960.

4. **Exact Inverse Model**:
   - By recording all state modifications to `mem[264..3455]` during forward SUBLEQ execution (83 cell updates across 21 pixel bit moves), the scramble process is completely deterministic and reversible.
   - Rewinding these 83 memory modifications in exact reverse order restores the original 80x39 binary image prior to execution.

---

## Verification Results — REJECTED

- **Forward Simulation Steps**: 11,846
- **State Updates Rewound**: 83
- **Image Dimensions**: 80 x 39 pixels (scaled 4x to 320 x 156 24-bit BMP)
- The generated image is the scrambled source slice, not a recovered predecessor.
- The proposed flag is unverified and must not be submitted as a solved result.
- See `approach_01_recover_transform_from_dump_FAILED.md`.
