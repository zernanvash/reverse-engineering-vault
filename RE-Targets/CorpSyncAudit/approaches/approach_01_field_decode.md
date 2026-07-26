# Approach 01 — Field-Wise Decoding

**Slug**: field_decode
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 30 min
**Tier**: 2
**Tools**: Python

---

## Evidence Basis

- Anomalous log contains 99 records with impossible/improbable values (wrong weekday, impossible seconds=64 in filename, year range 1991-2049)
- Normal FUN_14000402d only produces 7-record logs with current time and rand 0.40-0.59 latency
- 87/99 dates have deliberately wrong day-of-week
- The challenge statement says a contractor exfiltrated data from a backdoored binary

---

## Strategy

Extract all numeric and categorical fields from every anomalous record. Try mappings from field values to ASCII characters using various offsets and bit packing schemes. Filter results for flag prefix patterns (HTB{, flag{, etc.).

---

## Steps

1. Parse all 99 records into structured fields
2. For each field, try direct ASCII mapping and modulo encodings
3. Try composite encodings (year+month, latency=hour.minute, etc.)
4. Try bit-packing across fields within each record
5. Try reversing record order, reading by node groups

---

## Expected Output

A string matching `HTB{...}` or `flag{...}` or similar CTF flag format.

---

## Abort Criteria

- All field/offset/combination mappings produce non-printable/non-flag results
- Context window running low with no progress

---

## Solve Notes

Decoded 99 records into 396 bytes. Key insights:
- FUN_140003215 packs 4 bytes/record: fields XOR'd with weekday (l9), then bitpacked into 32-bit value
- 5 region bits control which fields are XOR'd (0x0c for hour, 0x1e for minute/second, 0x10 for day, 6 for month)
- Fingerprint XOR is BIG-ENDIAN bytewise (MSB first), unlike string XOR which is LE
- Fingerprint = 0x27 ^ GetLastError(2) ^ IDTR_limit(0x0FFD) ^ accumulator(0xf07ec97c) ^ tick_delta(0) = 0xf07ec6a4
- Shellcode is msfvenom x64 template with `net user backup_admin <b64> /add` command
- Flag: HTB{d473_71m3_4nd_64ckd00r5}
