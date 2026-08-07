# Approach 05 — 2-Round AES Integral/Square Attack via Aggressive Race Amplification

**Slug**: square_attack
**Status**: PENDING
**Confidence**: MEDIUM
**Estimated Time**: 2-3 hours
**Tier**: 4
**Tools**: Python, requests, concurrent.futures, numpy

---

## Evidence Basis

- Source: `app.py` line 160-166 (`spend_life_for_death`) — The life-decrement operation (`sess["lives"] -= 1`) is a Python dict mutation that is NOT atomic at the OS thread level. Between the `sess.get("lives", 0) <= 0` check and the `sess["lives"] -= 1` decrement, a TOCTOU race window exists.
- Source: `app.py` line 184-186 — Life is consumed BEFORE state validation. Failed states still consume lives but return encrypted ciphertext only on success.
- Source: Live race test (200 requests, 64 workers, 2026-07-29) — Exactly 16 succeeded with no amplification, suggesting server serializes requests OR uses thread-safe locking.
- Source: `crypto.py` lines 123-135 (`encrypt_block`) — SnowCipher is 2-round AES with full AES S-box, ShiftRows, MixColumns, standard AES-128 key schedule.
- Source: Approach 01-04 FAILED records — All standard cryptanalytic approaches (Z3, SAT, format oracle, differential) exhausted due to 16-pair limit.
- Source: `app.py` lines 51-68 (`pack_state`, `require_state_format`) — Byte 5 (score_lo) is NOT individually range-checked (only track/flags/LRC constrain it indirectly).

## Strategy

Two-phase attack:

### Phase A: Race Amplification to 256+ Death Saves

The server processes requests via a WSGI container (likely Gunicorn/uWSGI). While the test with 64 workers showed no race, this may be because:
1. The server has rate limiting per IP
2. The server uses a single-threaded event loop
3. The GIL prevents true parallelism for pure-Python handlers

However, critical observation: **each request consumes a life BEFORE state validation**. If we can race the `sess["lives"]` decrement, two requests could see `lives=16` simultaneously and BOTH decrement to 15, getting 2 ciphertexts for 1 life. With 16× amplification, 16 lives → 256 ciphertexts.

To maximize race win rate:
- Use keep-alive HTTP connections
- Fire from multiple source IPs (if available)
- Time requests to hit the GIL switch point
- Use raw sockets with pre-crafted HTTP requests

### Phase B: Integral (Square) Attack on 2-Round AES

With 256 ciphertexts (one Λ-set), execute the standard SQUARE attack:

1. **Create Λ-set of 256 valid states**: Vary score_lo byte (byte 5) from 0-255 while keeping bytes 0-4, 6-11, 13 constant. Track (byte 12), flags (byte 14), and LRC (byte 15) are RECOMPUTED for each state. This gives 256 valid states where bytes 5, 12, 14, 15 vary in a correlated fashion.

2. **Collect 256 ciphertexts** from 16 lives via the race amplifier. Each state encrypts under the SAME key.

3. **Standard Square Distinguisher**: For 2-round AES, after the first round's MixColumns, all 16 bytes are "balanced" (XOR over 256 texts = 0). After the second round's SubBytes (which is nonlinear), the balanced property partially breaks but can be detected by:

4. **Guessing rk2 byte-by-byte**: For each byte position j:
   - Guess rk2[j] (256 values)
   - For each guess: PARTIALLY DECRYPT the 256 ciphertexts through (rk2[j], IMC column j's relevant bytes, ISR, ISB) to get the value at the input of the SECOND round's SubBytes
   - Check if the XOR of these 256 values = 0 (balanced property)
   - Correct rk2[j] produces XOR = 0
   
   NOTE: Due to the IMC column mixing, guessing rk2[j] alone is insufficient — each IMC column mixes 4 bytes of rk2. The standard 2-round AES square attack requires guessing 4 bytes per column. With 4 columns, that's 4 × 2^32 = 2^34 operations.

5. **Refine**: Use the recovered rk2 to compute rk1 and rk0 via the key schedule inverse (verified correct in Approach 04). Then locally encrypt the winning state and submit to /api/load.

### Alternative: Use 16 Chosen Texts as a "Partial Square"

If race amplification fails (server is truly single-threaded), use the 16 available texts with a PARTIAL Λ-set. The balanced property over 16 texts is weak, but XOR of 16 carefully chosen texts might still reveal enough structure to constrain 1-2 key bytes.

## Steps

1. **Phase A — Race Test (Thorough)**:
   - Implement `race_test.py` in `artifacts/`
   - Test with varying worker counts (16, 32, 64, 128, 256)
   - Test with keep-alive connection reuse
   - Test with raw HTTP sockets (bypass requests library overhead)
   - Test interleaved request bursts (send 16, then immediately 16 more, etc.)
   - If any test produces >16 ciphertexts: we have a race!

2. **Phase A — Race Exploit (if vulnerable)**:
   - Create `race_exploit.py` in `artifacts/`
   - Generate 256 valid states varying score_lo (byte 5) 0-255
   - Submit all 256 via concurrent requests using the race
   - Collect all ciphertexts
   - Verify all pairs under same key (by cross-checking padding block)

3. **Phase B — Square Attack**:
   - Implement `square_attack.py` in `artifacts/`
   - Import crypto.py for reference encryption (for testing/debug)
   - Implement IMC, ISR, ISB for partial decryption (use crypto.py code)
   - Implement balanced property checker
   - Implement partial key guess (4 bytes of one column at a time)
   - Test against local reference with known key (not on live server)
   - Run on live server if race succeeds

4. **Phase B — Key Recovery**:
   - From rk2 columns, compute full rk2 via equation solving within each column
   - Derive rk1, rk0 via key schedule inverse
   - Verify: encrypt known death save states, compare with collected ciphertexts
   - Submit winning state ciphertext to /api/load

## Expected Output

- A successful race produces 256 ciphertexts under the same session key
- A successful square attack recovers rk2 byte-by-byte (or column-by-column)
- Full key recovery via key schedule inverse
- Winning ciphertext submitted to /api/load returns `{"ok": true, "win": true, "flag": "HTB{...}"}`

## Abort Criteria

- Phase A: Server consistently returns 16 or fewer ciphertexts despite aggressive racing — mark race as infeasible
- Phase B: Partial decryption takes >30 minutes for 2^34 column guesses — mitigate by precomputing ISB tables
- Phase B: Recovered key fails verification against known pairs — abandon and investigate apparent false positive
- Both phases exceed combined 3-hour time budget

## Notes

- The standard SQUARE attack on 2-round AES requires 256 ciphertexts. Without the race condition, this approach cannot work.
- If the server is properly thread-safe (mutex on session), the race will fail. In that case, the challenge likely has an INTENDED approach we haven't identified.
- The partial Λ-set alternative (16 texts) is NOT a standard technique and may not work. It's included as a hail-mary if the race fails.
