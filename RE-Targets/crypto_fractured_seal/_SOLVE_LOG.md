# SOLVE LOG — fractured_seal

**Binary**: RE-Targets/crypto_fractured_seal/artifacts/crypto_fractured_seal/fractured_seal.pem
**SHA256**: 3d5ee10b2314393bee32553abcc2b8a265bfcbb42954d7ad06792c1281143568
**Status**: SOLVED
**Flag**: HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}
**Last Updated**: 2026-07-29

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | coppersmith_partial_q | SOLVED | approaches/approach_01_coppersmith_partial_q.md |

---

## Handoff Notes

> Written at the end of each BUILD session. Read this before starting the next one.

- **BUG 1**: p_low hardcoded as 0xD26B in both solve_coppersmith.py and solve_refined.py. Correct value from tail fragment is 0xDA6B. Verified by decoding Base64 "2msCgYEAwLGx" → bytes da 6b 02 81 81 00 c0 b1 b1, where da 6b = last 2 bytes of p.

- **BUG 2**: q_high hex in solvers is 73 bytes (584 bits), but only 72 bytes (576 bits) are reliably known. The 73rd byte comes from decoding 30 base64 chars from line 15 (rather than 28 = 21 bytes). The final 2 chars of the 30-char prefix ("ri") are incomplete (only 2/4 of a base64 group), and the next 2 chars are stars (unknown). Decoding with 'A' padding produces a wrong byte. Only 28 chars = 21 bytes from line 15 are reliable → q_high = 3 (tail) + 48 (line 14) + 21 (line 15) = 72 bytes.

- **BUG 3**: kbits = 448, not 440. Since q_high is 72 bytes = 576 bits, the unknown portion is 1024 - 576 = 448 bits.

- **BUG 4**: Root-finding in current solvers is insufficient. After LLL reduction, the short vector gives a polynomial h(y) with root y0 = x0/X. The current code tries small y values (±10000), rational root theorem (wrong because y0 is rational not integer), and gcd with small shifts. None of these can find a 448-bit root. Need to compute y0 = -v0/v1 from each short vector, then compute x0 = round(y0 * X) = round(-v0/v1 * X), and check gcd(n, A + x0) for x0 and nearby values.

---

## Evidence Summary

Consolidated facts established across all attempts. Append; never overwrite.

- 2026-07-29: Damaged PEM has ~267 known bytes covering DER prefix (n bytes 0-254, version, SEQUENCE header)
- 2026-07-29: Last byte n[255] at DER offset 267 is unknown; must be odd; 128 candidates
- 2026-07-29: Tail fragment at raw offset 663-671: da 6b 02 81 81 00 c0 b1 b1 = last 2 bytes of p || INTEGER header for q || first 3 bytes of q
- 2026-07-29: p_low = 0xDA6B (last 2 bytes of p at DER offsets 663-664)
- 2026-07-29: q_high = C0 B1 B1 + line14 (48 bytes) + line15_first_28_chars (21 bytes) = 72 bytes = 576 bits
- 2026-07-29: q_high hex = c0b1b1709eff60282af463c34b5e9c1cf35912662b6d25fe6adcd40413b68cb620d106d77e2b532077d4fb9e43a88c4540e72ef826a1acf41044ea1900020f8342dd68677edd1dff
- 2026-07-29: Coppersmith/Howgrave-Graham with m=4 gives LLL bound ~2^4036 < target ~2^4095 ✓
- 2026-07-29: SOLVED via GCD root extraction across LLL short vectors (`solver_gcd.py`). Excluded LLL row 8, computed gcd of constant terms v_0 to recover q_low = 0xae2e048fd572a75b43014db4bc5399091df8335a84a92df5e5ec3b2e05ee85d2abb98215142ccfa5925a50ded8fd178aa9bf0103114e079f. Decrypted flag: HTB{r3c0v3r1ng_RSA_k3ys___l1k3___Me0w___me0o00o0o0w___Me0w}
