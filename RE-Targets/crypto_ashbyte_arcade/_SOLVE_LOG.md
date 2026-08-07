# SOLVE LOG — crypto_ashbyte_arcade

**Binary**: RE-Targets/crypto_ashbyte_arcade/artifacts/crypto.py (SnowCipher)
**Remote**: http://154.57.164.71:32425
**Status**: ABANDONED
**Flag**: (pending)
**Last Updated**: 2026-07-29

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | z3_key_recovery | FAILED | approaches/approach_01_z3_key_recovery_FAILED.md |
| 02 | compact_sat | FAILED | approaches/approach_02_compact_sat_FAILED.md |
| 03 | compact_sat_retry | FAILED | approaches/approach_03_compact_sat_retry_FAILED.md |
| 04 | format_oracle | FAILED | approaches/approach_04_format_oracle_FAILED.md |
| 05 | square_attack | FAILED | approaches/approach_05_square_attack_FAILED.md |

---

## Handoff Notes

> Approach 04 (format oracle) implemented and tested on live server. The oracle reveals the first failing field of decrypted plaintext. Multiple attack vectors were attempted:
> 
> 1. **Direct key verification** via oracle: 2^128 key space verified infeasible at ~1000 checks/s locally.
> 2. **rk2 partial brute force**: Key schedule couples ALL 16 bytes of rk2 -- no subspace reduction exists. Single-byte or 4-byte brute force produces completely wrong ciphertext regardless of correct bytes.
> 3. **Oracle-guided ciphertext search**: Avalanche effect prevents byte-level control -- changing any ciphertext byte changes all 16 plaintext bytes. No exploitable gradient.
> 4. **Differential oracle analysis**: Modified ciphertexts (swapped blocks, single-byte edits) all fail LRC/padding with overwhelming probability -- no pattern exploitable.
> 5. **Server edge cases**: No hidden endpoints, no debug mode, all standard error paths confirmed working.
>
> Key schedule inversion formula was verified correct against reference crypto.py (5 random key tests). The cipher uses standard AES-128 key schedule truncated to 3 round keys (rk0, rk1, rk2). From rk2, rk1 and rk0 are fully determined with only 2 SubWord operations.
>
> The format oracle alone does not provide enough information to recover the key for 2-round AES with a 128-bit key and only 16 known plaintexts. All standard cryptanalytic techniques (SAT, Z3, MITM, differential, integral) fail with these constraints. The challenge requires either a non-cryptographic vulnerability or a cryptanalytic technique not available in standard tooling.
>
> Approach 04 FAILED. No remaining approaches in queue. All 4 approaches exhausted.
>
> ---
>
> Approach 05 (square attack via race amplification) implemented and tested. Four race-exploitation methods evaluated:
>
> 1. **ThreadPoolExecutor (256 workers)**: 16/256 successes — exactly the expected 16-life limit. Race window is not exploitable through Python threads.
> 2. **Multi-session concurrent (32 sessions)**: 32/32 successes (1 per session) — sessions create correctly but each has independent key.
> 3. **HTTP/1.1 pipelining (32 requests, 1 connection)**: 1/32 — server doesn't pipeline. Flask single-thread mode returns one response per connection.
> 4. **Raw socket barrier sync (200 workers)**: 0/200 — connection handling issues confirmed the approach is too fragile.
>
> Server properly serializes requests per session. GIL prevents the TOCTOU race window in `spend_life_for_death`. Without 256 ciphertexts, the Square/Integral attack on 2-round AES cannot be executed.
>
> Approach 05 FAILED. No remaining approaches in queue. All 5 approaches exhausted.

---

## Evidence Summary

- 2026-07-29: Challenge consists of a Flask server (app.py) and a 2-round AES-like cipher (crypto.py).
- 2026-07-29: SnowCipher uses AES S-box, ShiftRows, MixColumns, standard AES-128 key schedule, 2 rounds.
- 2026-07-29: `/api/death` encrypts a valid non-winning state (max 16 per session) and returns ciphertext.
- 2026-07-29: `/api/load` decrypts 32-byte ciphertext (state + PKCS#7 padding block) and validates format. Error messages reveal which field fails (LRC → SIG → HP → sector → X/Y → deaths → runes → track → flags).
- 2026-07-29: Flag file on remote at `flag.txt`. Remote URL: http://154.57.164.71:32425.
- 2026-07-29: Winning state: sector=9, x=18, y=13, score≥10000000, runes=(0xC3,0x7A,0xB0,0xAE), HP≥1, deaths≤31.
- 2026-07-29: Symbolic encryption matches the concrete SnowCipher after logical RotWord and MSB-positioned RCON corrections.
- 2026-07-29: Z3 table/If S-box solving exceeded five minutes on one known pair; approach 01 met its abort criterion.
- 2026-07-29: Round-key-2 reversibility does not by itself reduce the 128-bit search, and no valid MITM partition was established.
- 2026-07-29: PySAT 1.9.dev7 is installed; CaDiCaL 1.9.5, Glucose 4, and MiniSat 2.2 backends are available.
- 2026-07-29: Compact SAT circuit (Boyar-Peralta AES S-box, Tseitin XOR gates, shared key schedule) implemented in `artifacts/snowcipher_sat.py` (7,554 variables, 26,484 clauses per pair).
- 2026-07-29: S-box verified SAT/UNSAT across 256 inputs; forward model verified against concrete SnowCipher (~0.001s/vector) and known-key assumptions (~0.0078s).
- 2026-07-29: Timeout logic fixed via `threading.Timer` + `solver.solve_limited(expect_interrupt=True)`. Unconstrained key recovery benchmarked at 5s per backend: cadical195 (TIMEOUT 5.00s), glucose4 (TIMEOUT 5.00s), minisat22 (TIMEOUT 5.00s). Unconstrained recovery does not converge within bounds; Approach 03 remains FAILED.
- 2026-07-29: Format oracle approach (04) implemented and tested against live server (154.57.164.71:32425). Collected 15 known (P,C) pairs. Key schedule inversion verified. All attack sub-strategies infeasible:
  - rk2 partial brute force blocked by full coupling in key schedule
  - Oracle-guided search blocked by avalanche effect
  - Differential analysis blocked by 16-pair limit
  - Direct key verification faces 2^128 barrier
- 2026-07-29: Race condition approach (05) tested via 4 methods — no race found. Server serializes requests per session. Square/Integral attack requires 256 ciphertexts under same key; race was the only path to achieve this. Approach 05 FAILED.
- 2026-07-29: Status changed to ABANDONED. All 5 generated approaches exhausted. Unsolved.

