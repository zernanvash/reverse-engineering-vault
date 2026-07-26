# SOLVE LOG — CorpSyncAudit

**Binary**: RE-Targets/CorpSyncAudit/artifacts/rev_CorpSyncAudit/CorpSyncAudit.exe
**SHA256**: 5f6164ae260b6c8341364cfbffe2c5589bfe9099d7b84c16b8bb8369009f7b16
**Status**: SOLVED
**Flag**: HTB{d473_71m3_4nd_64ckd00r5}
**Last Updated**: 2026-07-26

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | field_decode | SOLVED | approaches/approach_01_field_decode.md |

---

## Handoff Notes

> Written at the end of each BUILD session. Read this before starting the next one.

- Session started 2026-07-26. Creating initial docs and implementing field-wise decoder.
- Anomalous log has 99 records, 11984 bytes. Session header: 2026-05-21T15:06:54.187353.
- Prior analysis established: XOR key, decoded strings, server interaction, but no approach files or solve docs existed.
- Approach 01: extract flag from all 99 anomalous records by treating field values as encoded data.

---

## Evidence Summary

- 2026-07-26: XOR key {0x9F, 0x50, 0x66, 0x20} decodes all encrypted strings in .rdata
- 2026-07-26: Binary connects to 127.0.0.1:4445, sends SYNC_TEST, receives JSON baseline
- 2026-07-26: Challenge server at 154.57.164.69:32674 responds to SYNC_TEST with JSON
- 2026-07-26: Normal logs have 7 records each, ~933-956 bytes
- 2026-07-26: Anomalous log uniquely has 99 records, 11984 bytes, impossible field values
- 2026-07-26: FUN_14000402d only generates normal logs (GetLocalTime, rand latency 0.40-0.59)
- 2026-07-26: 87 of 99 anomalous dates have intentionally wrong day-of-week
- 2026-07-26: Year range 1991-2049 (58 distinct values)
- 2026-07-26: FUN_140003215 packs 99 records into 396 bytes using bitfield encoding (5 region bits control XOR on fields)
- 2026-07-26: Fingerprint = 0x27 ^ GetLastError(2) ^ IDTR_limit(0x0FFD) ^ accumulator(0xf07ec97c) ^ tick_delta(0) = 0xf07ec6a4
- 2026-07-26: BIG-ENDIAN bytewise XOR with fingerprint (MSB first), unlike LE XOR for string table
- 2026-07-26: Decoded shellcode is msfvenom x64 template with injected `net user backup_admin <b64> /add` command
- 2026-07-26: Base64 `SFRCe2Q0NzNfNzFtM180bmRfNjRja2QwMHI1fQ==` decodes to HTB{d473_71m3_4nd_64ckd00r5}
