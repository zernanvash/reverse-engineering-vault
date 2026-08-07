# Omega — l3akCTF Writeup

> **Category**: Reverse Engineering · **Platform**: l3akCTF · **Difficulty**: medium-hard
> **Binary**: `executor` (ELF64 x86-64, PIE, stripped, Full RELRO, canary, NX, FORTIFY)
> **SHA256**: `ab7bad24474190cf69ebd59db294f58cb57544cf793ab01b650ef379910a7ddf`
> **Server**: `omega.instances.ctf.l3ak.team:1337` (TLS-only)
> **Flag**: `L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}`

---

## 1. TL;DR

`executor` is a "PRX job executor": it validates a custom container format with a
SHA-256 authenticator, then runs the job bytecode in a custom 32-bit VM. The
authenticator is a plain `SHA-256(secret || body)` — no HMAC — and the PRX header's
**entry-point field is not part of the authenticated body**. That gives a classic
**length-extension attack**:

1. Rewrite the entry point to point at bytes we append to the file.
2. Append canonical SHA-256 padding + a small VM payload that opens the flag file and
   prints it.
3. Compute the forged tag from the original tag by continuing the SHA-256 state.
4. Submit the job as one line of base64 over TLS. The remote secret length (15) is
   brute-forced by submitting one candidate per length.

One twist: the README says the flag is at `/challenge/flag.txt`, but the deployed
instance has **no `/challenge` directory at all** — the flag lives in the executor's
working directory as `flag.txt`.

---

## 2. Challenge Description

> Omega is a job executor: it accepts jobs and runs them inside its virtual machine.
> The flag is at `/challenge/flag.txt` on the server.

Handout files:

| File              | Description                          |
| ----------------- | ------------------------------------ |
| `executor`        | The executor binary the server runs. |
| `echo.remote.prx` | An example job; runs on the remote.  |
| `echo.local.prx`  | The same job, for local runs.        |

Local run:

```bash
SECRET=00112233445566778899aabbccddeeff ./executor echo.local.prx
```

The local secret is provided so the challenge can be solved/validated offline; the
remote server has its own unknown secret.

---

## 3. Triage

```bash
file executor            # ELF 64-bit LSB pie executable, x86-64, stripped
sha256sum executor
python3 -c "from pwn import *; e=ELF('./executor'); print(e.checksec())"
```

- ELF64 x86-64, PIE, stripped, Full RELRO, stack canary, NX, FORTIFY.
- Imports are unremarkable (`read`, `write`, `open`, `fork`, `pipe`, `dup2`, `fprintf`…).
- The interesting code starts at `main` (Ghidra: `FUN_001015c0`):
  read the job file → fork a verifier child → on success load the job into a VM → run it.
- An embedded second PRX file sits in `.rodata` at file offset `0x4500` — this is the
  verifier program, itself executed in the same VM.

---

## 4. The PRX Container Format

Dumping `echo.local.prx` (1552 bytes):

```
0000  "PRX\0"            magic
0004  version
0005  nsegs = 2
0008  entry   = 0x004001f4     <-- NOT authenticated
000c  flags
0010  auth tag (32 bytes)      <-- SHA-256(secret || body)
0030  seg descriptors, 16 bytes each:
      { foff, vaddr, fsz, msz }
      seg1: foff=0x50  vaddr=0x400000 fsz=0x220 msz=0x220
      seg2: foff=0x270 vaddr=0x401000 fsz=0xffffffff msz=0x3a0
0050  segment 1 bytes (0x220 bytes)
0270  segment 2 bytes (the VM program + strings)
```

Key observations:

- `echo.local.prx` and `echo.remote.prx` differ **only** in the 32-byte tag at
  `0x10..0x2f` — the job is identical, only the secret differs.
- `seg2` has `fsz = 0xffffffff` — a sentinel meaning **"copy from file offset to EOF"**.
  Appending bytes to the file extends `seg2` in VM memory.

### The authenticator

The parent forks a child that runs the embedded verifier PRX. The protocol on the pipe:

```
[u32 BE secret_len][secret][u32 BE body_len][body = job[0x30:]][32B tag]
```

The verifier computes `SHA-256(secret || body)` and compares against the tag. Empirical
confirmation (local, with the handout secret):

```python
import hashlib
data = open("echo.local.prx","rb").read()
tag, body = data[0x10:0x30], data[0x30:]
SECRET = bytes.fromhex("00112233445566778899aabbccddeeff")
assert hashlib.sha256(SECRET + body).digest() == tag   # ✓
```

The verifier's SHA-256 is textbook: standard K table (64 constants), standard H0–H7
initial state, big-endian bit-length padding, and a **constant-time 32-byte
OR-accumulate** comparison — no weak compare, no shortcut. (Corrupting one tag byte
locally gives `[-] Verification failed`, exit 1.)

### Two vulnerabilities

1. **Length extension**: `tag = SHA-256(secret || body)` with no HMAC/keyed padding.
   Given `tag`, `len(secret)`, and `body`, an attacker can compute the tag of
   `secret || body || pad || extension` without knowing the secret.
2. **Unauthenticated entry point**: the header (`0x00..0x0f`), including the entry
   point at `0x08`, is never hashed and never sent to the verifier. The loader takes
   `entry` from the header, sets VM PC to it, and runs.

---

## 5. Reversing the VM

The VM is a 32-bit, PowerPC-flavored instruction set with a scrambled encoding.
Ghidra's decompile of the dispatcher (`FUN_00101c60`) gives the full picture.

### Instruction encoding

Words are u32 little-endian. Field extraction:

```
P  = (W >> 11) & 0x3f     opcode
rS = (W >>  6) & 0x1f
rB = (W >> 17) & 0x1f
rA = (W >> 22) & 0x1f
S  = W & 0x3f             X-form sub-opcode
```

Immediates are **scrambled across non-contiguous bit groups**:

```python
def imm16(w):   # D-form immediate (signed)
    i = (w & 0x3f) | (((w >> 27) & 0x1f) << 6) | (((w >> 17) & 0x1f) << 11)
    return i - 0x10000 if i & 0x8000 else i

def li26(w):    # branch target immediate
    return ((w >> 0x1b) << 6) | (w & 0x3f) | ((w >> 1) & 0x3e00000) | \
           ((w & 0x7c0) << 10) | ((w >> 6) & 0xf800)
```

Encoder (used for the payload; verified by round-tripping **724/724** instruction words
from the sample jobs back to identical bytes):

```python
def encD(P, rS, rA, imm):          # addi/lwz/stw/lbz/stb/lhz/sth/andi/xori/ori/lis/cmplwi/cmpwi
    imm &= 0xffff
    return (P << 11) | (rA << 22) | (rS << 6) | (imm & 0x3f) | \
           (((imm >> 6) & 0x1f) << 27) | (((imm >> 11) & 0x1f) << 17)

def encX(S, rD, rA, rS):           # X-form register ops
    return (6 << 11) | S | (rA << 22) | (rS << 6) | (rD << 17)
```

### Instruction set (from the dispatcher)

- **X-form** (`P == 6`): `add/sub/mullw/divw/mulhwu/cmpw/sc/nor/srw/sraw/mfhi/cmplw/mtmq/
  srwi/mtrm/slw/jr/srawi/blrl/and/divwu/mflo/xor/slwi/or`, plus `trap` (halt).
- **D-form**: `lwz` (8/0x27), `lhz` (0xa), `lbz` (0xe/0x34/0x3c), **`stb` (0x11)**,
  `stw` (0x21/0x3e), `sth` (0x31), `addi` (0x25/0x35), `lis` (0x1e), `andi/xori/ori`
  (0xd/0xf/0x1c), `cmplwi` (0x37), `cmpwi` (0x3d), `lha` (0x2a).
- **Branches**: `b` (3), `bl` (0x32), `bne` (4), `beq` (0x30), `blez` (0x12),
  `bgtz` (0x33), sign-test branch (1).
- Trap: exit with status `0x85`.

> ⚠️ **Gotcha**: both `P=0x11` and `P=0x18` decode to "stb" textually, but in the
> dispatcher only **`P=0x11` stores one byte** (`FUN_00102d50`). `P=0x18` calls
> `FUN_00101b80` — a *partial unaligned word store* (writes a slice of a 32-bit word).
> The diagnostic payload initially used `P=0x18` and silently wrote nothing useful.
> Always confirm semantics against the dispatcher decompile, not just the encoder.

### Syscalls (`FUN_001031c0`)

Convention: `r2` = syscall number (and result), `r4/r5/r6` = args, `r7` = error flag
(0 = OK), VM memory addresses are translated through the VM page table.

| nr     | call       |
|--------|------------|
| 0xfa1  | `exit(status = r4 & 0xff)` |
| 0xfa3  | `read(fd, buf, len)` |
| 0xfa4  | `write(fd, buf, len)` |
| 0xfa5  | `open(path, flags, mode)` — flags 0 = O_RDONLY |
| 0xfa6  | `close(fd)` |
| 0xfb3  | `lseek(fd, off, whence)` |

### Loader behavior (`FUN_00102940`)

- Sets VM PC from header `entry` at `0x08` with **no bounds check**.
- `seg2 fsz=0xffffffff` ⇒ copies from `foff` to EOF — appended bytes land in VM memory
  at `vaddr + (filesize - foff)`.
- VM memory is paged lazily (4 KiB pages): writes allocate pages on demand, reads of
  unmapped pages return 0. So an appended payload region is fully usable, and a read
  buffer beyond the copied file extent is fine (the `read` syscall allocates the pages).

---

## 6. Building the Attack

### Length-extension forge

Pure-Python SHA-256 with a settable initial state (`forge_lenext.py`):

```python
def length_extend(tag, orig_len, extension):
    """Given SHA-256(secret||body) = tag with orig_len = len(secret||body),
    return the tag of secret||body||pad1||extension, plus pad1."""
    pad1 = sha256_padding(orig_len)               # 0x80 + zeros + BE64 bit length
    total = orig_len + len(pad1) + len(extension)
    state = tuple(struct.unpack(">8I", tag))      # continuation state
    return sha256_continue(state, pad1 + extension, total), pad1
```

Self-test: `length_extend(tag, L+B, payload)` must equal
`hashlib.sha256(secret + body + pad1 + payload).digest()` — passes.

### The file layout

```
0x00  header (magic, entry=PAYLOAD_VADDR, flags, tag' ...)
0x30  original body (descriptors + segments)   -- unchanged, byte-for-byte
...   SHA-256 canonical padding (pad1)
...   gap bytes (alignment, part of the extension!)
...   payload blob (VM code + strings)
```

- `pad1 = sha256_padding(L + len(body))` where `L` = secret length.
- Payload vaddr: `V = align4(appended_vaddr + len(pad1))`. The VM fetches 4-byte words,
  so the code **must** start 4-byte aligned.
- The gap bytes between pad1 and the payload are *part of the extended message* — they
  must be included in the input to `length_extend`, not just written to the file.

```python
raw_v = appended_v + len(pad1)
V     = (raw_v + 3) & ~3
gap   = V - raw_v
new_tag, pad1 = length_extend(tag, L + B, b"\x00" * gap + payload)
```

### The VM payload

Straight-line code, no branches, no stack:

```
lis r18, path_v; ori r18, r18, lo     # path string
or  r4, r18, r0                        # r4 = path
addi r5, r0, 0                         # flags = O_RDONLY
addi r6, r0, 0                         # mode = 0
addi r2, r0, 0xfa5; sc                 # open()
or  r16, r2, r0                        # r16 = fd
or  r4, r16, r0                        # r4 = fd
lis r19, buf_v; ori r19, r19, lo
or  r5, r19, r0                        # r5 = buffer
addi r6, r0, 0x200                     # len = 512
addi r2, r0, 0xfa3; sc                 # read()
or  r17, r2, r0                        # r17 = n
addi r4, r0, 1                         # fd = stdout
or  r5, r19, r0; or  r6, r17, r0       # buf, n
addi r2, r0, 0xfa4; sc                 # write(1, buf, n)
addi r4, r0, 0
addi r2, r0, 0xfa1; sc                 # exit(0)
```

A diagnostic variant reports `[result & 0xff, errflag]` per syscall by storing two
bytes to a scratch VM cell with `stb` and writing them:

```
stb r2, 0(r19)      # result byte
stb r7, 1(r19)      # error flag byte
addi r4, r0, 1      # stdout
or  r5, r0, r19
addi r6, r0, 2
addi r2, r0, 0xfa4; sc   # write(1, scratch, 2)
```

### Local validation

```bash
SECRET=00112233445566778899aabbccddeeff ./executor job_flag_local.prx
# [+] Verified
# LOCAL_TEST_FLAG_12345
```

The forged local job (secret length 16) verifies and executes, printing the test flag
file. Byte-diff of the forged file vs. the sample shows changes **only** at header
`0x08` (entry) and `0x10..0x2f` (tag) — the original body is preserved byte-for-byte.

---

## 7. Remote Interaction

The server speaks only TLS:

```bash
timeout 45 bash -c '{ base64 -w0 job.prx; echo; sleep 15; } | \
  openssl s_client -quiet -connect omega.instances.ctf.l3ak.team:1337 \
  -servername omega.instances.ctf.l3ak.team 2>/dev/null'
```

```
== PRX job executor ==
submit your PRX job as one line of base64:
[+] Verified
```

- Garbage base64 → `[-] invalid base64`
- Wrong tag → `[-] Verification failed`
- Correct tag → `[+] Verified` (stderr); the job's own output (stdout) is captured too.

### Brute-forcing the secret length

`L` (secret length) determines `pad1` and therefore the forged tag. Submit one job per
candidate length `L = 1..64`; only the correct `L` passes verification:

- `L = 1..14, 16..64` → `[-] Verification failed`
- **`L = 15` → `[+] Verified`** ⇒ remote secret length = 15.

### Finding the flag (the twist)

First flag job with `/challenge/flag.txt` verified fine but printed NULs. The
diagnostic payload revealed why:

```
[+] Verified
02 01 09 01 00 00 ...   (open → ENOENT(2), err=1; read → EBADF(9), err=1; write 9 NULs)
```

`/challenge/flag.txt` does **not exist** on the deployed instance. A multi-path probe
job (open each path, report `[res, err]`):

| path | result |
|---|---|
| `/challenge/flag.txt` | `02 01` ENOENT |
| `/challenge/flag` | `02 01` ENOENT |
| `/flag.txt` | `02 01` ENOENT |
| `/flag` | `02 01` ENOENT |
| `/challenge/` | `02 01` **ENOENT — directory missing** |
| `/` | `03 00` OK (fd 3) |
| `/etc/passwd` | `03 00` OK |
| `/proc/self/cwd/flag.txt` | `04 00` **OK — flag is in the CWD** |
| `flag.txt` (relative) | `05 00` OK |

The README's path is simply wrong for this deployment: the flag file sits in the
executor's working directory. Rebuilding the payload with the relative path
`flag.txt` and submitting:

```
[+] Verified
L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}
```

(Confirmed twice: diagnostic run showed `fd=3, err=0; n=0x37 (55 bytes), err=0`
followed by the flag bytes; clean run printed the flag line.)

---

## 8. Flag

```
L3AK{M45k3d_1n$truct!on5_P3rmu+ed_5u8s+1tut3d_954247ee}
```

("Masked instructions, permuted, substituted" — a nod to the scrambled VM encoding.)

---

## 9. Artifacts

All under `RE-Targets/rev_omega/artifacts/`:

| File | Purpose |
|---|---|
| `vm_asm.py` | VM encoder (D-form/X-form/li26), round-trip verified 724/724 words |
| `vm_disasm.py` | VM disassembler |
| `forge_lenext.py` | Pure-Python SHA-256 with settable state — length-extension forge |
| `payload.py` | Payload builders: `build_payload` (open/read/write/exit + diag), `build_probe_payload` (multi-path open probe) |
| `make_jobs.py` | Job driver: builds local/remote/L-brute/diag/probe jobs |
| `job_flag_remote_cwd.prx` | Final clean flag job (relative `flag.txt`) |
| `job_flag_remote_cwd_diag.prx` | Final diagnostic job |
| `probe_remote.prx`, `probe_remote2.prx` | Path-discovery probes |
| `echo.local.prx`, `echo.remote.prx`, `verifier.prx` | Sample jobs + embedded verifier |

---

## 10. Lessons

1. **Authenticator ≠ integrity**: a plain hash over `secret || body` with an
   unauthenticated control field (entry point) is forgeable via length extension.
   Use HMAC (or at least `H(secret || H(body))`), and authenticate *everything* the
   loader trusts, including the entry point.
2. **Verify semantics, not just encoding**: re-encoding a word correctly does not mean
   you know what it does. Confirm opcode meaning against the dispatcher (this cost a
   round-trip: `P=0x18` looked like `stb` but was a partial word store).
3. **Instrument before guessing**: the 2-byte `[result, err]` diagnostic payload turned
   "payload does nothing" into "open fails with ENOENT" in one submission.
4. **Never trust the README's paths**: probe the deployed filesystem. The flag was in
   the CWD, not at `/challenge/flag.txt`.
5. **Alignment matters in emulators**: a misaligned fetch meant the first remote run
   silently read padding instead of code; 4-byte alignment (with gap bytes folded into
   the extension) fixed it.
