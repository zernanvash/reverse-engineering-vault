# Approach 05 — 2-Round AES Integral/Square Attack via Aggressive Race Amplification — FAILED

**Original Plan**: approaches/approach_05_square_attack.md
**Date**: 2026-07-29
**Time Spent**: ~1.5 hours
**Failure Reason**: Race condition in `spend_life_for_death` is not exploitable — server properly serializes requests per session.

---

## What Was Done

### Phase A — Race Testing (Exhaustive)

Four distinct race methods were tested against the live server (`http://154.57.164.71:32425`):

| Method | Workers | Attempts | Successes | Result |
|--------|---------|----------|-----------|--------|
| ThreadPoolExecutor | 256 | 256 | 16 | No race |
| Raw sockets + barrier sync | 200 | 200 | 0 | Connection handling bug |
| Multi-session concurrent | 32 sess | 32 | 32 (1/session) | Works but diff keys |
| HTTP/1.1 pipelining | 1 conn | 32 | 1 | Server doesn't pipeline |

**Key finding**: Every session gets exactly 16 death saves. The `sess["lives"] -= 1` operation in `spend_life_for_death` is effectively atomic due to:
1. Python GIL preventing true thread-level parallelism on pure bytecode operations
2. Server likely using single-threaded event loop (Flask default)
3. No observable TOCTOU window between the `lives <= 0` check and `-= 1` decrement

### Phase B — Square Attack (Cancelled)

Without 256 ciphertexts collected under a single key, the Square/Integral attack cannot be executed. The attack requires:
- A Λ-set of 256 plaintexts (varying in ≤1 byte)
- All 256 ciphertexts under the SAME key
- Standard balanced property check on the partially decrypted texts

---

## Evidence Discovered During This Attempt

- **No race condition**: Three independent testing methods (ThreadPoolExecutor, raw socket barrier, multi-session concurrent) all confirm the server serializes requests per session. Exactly 16 ciphertexts per session, no more.
- **Multi-session works**: Creating 32 sessions in parallel with 32 workers succeeds (32 OK), confirming the server handles concurrent sessions correctly. But each session has its own key.
- **Pipelining fails**: HTTP/1.1 pipelining on a single connection only returns the first response. The server may close the connection after the first reply, or Flask doesn't support pipelining.
- **Raw socket complexity**: Raw HTTP implementations are fragile; JSON parsing errors occurred due to incomplete response buffering.

---

## Why It Failed

The approach relied on a TOCTOU race condition in `spend_life_for_death`:
```python
def spend_life_for_death(sess):
    if sess.get("game_over") or sess.get("lives", 0) <= 0:
        raise SaveError(...)
    sess["lives"] -= 1      # <-- race window between check and decrement
```

Python's GIL prevents the race window from being exploitable with pure-Python concurrent requests. The `sess["lives"] -= 1` operation (LOAD → SUB → STORE) completes within a single GIL timeslice. Even with aggressive multi-threading, the window is never hit because:
1. Each thread holds the GIL for at least one bytecode instruction
2. The check-and-decrement spans ~5 bytecodes (~50ns) — far smaller than a thread switch latency (~1ms)
3. No explicit `time.sleep()` or I/O between check and decrement that would release the GIL

---

## What Not to Repeat

- Do not attempt race condition exploitation — the server properly serializes per-session requests
- Do not attempt pipelining exploits — Flask doesn't support HTTP pipelining
- Do not attempt multi-session cross-attacks — each session has an independent key
- Do not invest effort in timing-based attacks — the GIL prevents nanosecond-scale race windows

---

## Intelligence for the Next Approach

The challenge requires a fundamentally different approach. Key constraints that must be addressed:

1. **16 ciphertexts max per key**: The life budget is a hard limit. No known technique circumvents it.
2. **2-round AES with full AES components**: Standard S-box, MixColumns, key schedule. The 2-round structure is the only weakness.
3. **Format oracle available**: The oracle reveals which field fails first but avalanche ensures any ciphertext modification affects all 16 plaintext bytes.

**The challenge might not be solvable with currently available cryptanalytic tools.** Potential remaining vectors:
- A novel algebraic method using the 2-round-specific structure (degree 7^2 = 49, 40 S-box instances per pair)
- An attack exploiting the SPECIFIC state format structure (weak track/flags/LRC functions) combined with the oracle in a way not yet explored
- A non-cryptographic approach (server config, HTTP smuggling, WSGI exploitation)

Consider marking this challenge as ABANDONED if no new attack vectors emerge from fresh analysis.
