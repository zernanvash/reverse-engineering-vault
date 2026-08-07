# Approach 04 — Format Oracle Key Recovery

**Slug**: format_oracle
**Status**: IN_PROGRESS
**Confidence**: LOW
**Estimated Time**: 2-4 hours
**Tier**: 3
**Tools**: Python, requests, SnowCipher (local reference)

---

## Evidence Basis

- SAT/Z3 key recovery proven infeasible: all three CDCL backends (CaDiCaL, Glucose, MiniSat) exhaust conflict budgets without finding the key on 2-round AES (Approach 03).
- `/api/load` decrypts submitted ciphertexts and validates plaintext format sequentially, returning the first failing field as an error message.
- Validation order (from `app.py`): LRC(byte15) → SIG(byte0=0x4E) → HP(byte1∈[1,9]) → SECTOR(byte2∈[1,9]) → X/Y(bytes3-4) → DEATHS(byte13≤31) → RUNE_XOR(bytes8-11) → TRACK(byte12) → FLAGS(byte14).
- 16 death saves per session yield known (P, C) pairs under a consistent session key.
- The `/api/load` endpoint is unbounded (no per-session limit), allowing unlimited oracle queries.

---

## Strategy

Use the format oracle as a partial-plaintext verification oracle. For each candidate round-key-2 (rk2) guess:
1. Invert the AES-128 key schedule to derive rk1 and rk0.
2. Encrypt the winning state P* under the derived key.
3. Submit the resulting ciphertext C* to `/api/load`.
4. The oracle response reveals whether the plaintext is valid and whether it is winning.

Since direct 2^128 enumeration of rk2 is infeasible, we must exploit structure:
- **rk2 column-wise brute force**: IMC operates on 4-byte columns in the first decryption step. Guess 4 bytes of rk2 at a time (2^32), set remaining 12 bytes to those from a known (P, C) pair (ripped from the known key-schedule relationship), and verify with the oracle.
- **Oracle feedback as constraint**: The error message ("bad LRC", "bad SIG", etc.) gives partial information about the decrypted plaintext, which constrains rk2.
- **Multiple known pairs**: Each known (P_i, C_i) pair provides a consistency check independent of the oracle.

---

## Steps

1. Write `oracle_attack.py` with:
   - Session management (start, collect death saves)
   - Oracle query function (submit ciphertext, return error type / success)
   - rk2 candidate generation using key schedule inversion
   - Local SnowCipher encryption for candidate verification
   - Automated search loop that submits winning-state ciphertext to oracle

2. Phase 1 — Oracle Baseline:
   - Start session, collect 16 death saves
   - Verify known pairs load correctly
   - Verify modified ciphertexts produce expected error messages

3. Phase 2 — rk2 Search:
   - Attempt column-wise brute force on rk2 (32 bits at a time)
   - For each column guess, compute full key, encrypt winning state, query oracle
   - If oracle returns winning state, extract flag

4. Phase 3 — If direct brute force fails:
   - Try guided search using oracle error as feedback
   - Attempt to use the oracle to recover rk2 byte by byte

---

## Expected Output

- A verified flag from the server

## Abort Criteria

- Oracle reveals no exploitable structure after 10,000 queries
- Key recovery via oracle proves as infeasible as direct brute force
- All tested 4-byte rk2 subspaces return identically "bad LRC" errors (confirming full diffusion prevents column-wise isolation)
