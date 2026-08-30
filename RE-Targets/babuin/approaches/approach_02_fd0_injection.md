# Approach 02 — FD0 Parse-Time Injection

**Slug**: fd0_injection
**Status**: PENDING
**Confidence**: MEDIUM
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Python, base64, nc, babuin, strace

---

## Evidence Basis

- `src/parser.cpp:readSourceFile` uses `std::ifstream` + `rdbuf` to read forage file until EOF.
- `src/parser.cpp:parseProgramFileImpl` recursively handles `forage "/proc/self/fd/0"` which locally merges stdin pipe content (verified: `jungle Test` injected via pipe gives `hi`).
- Remote `input()` needs delayed send (verified). FD0 forage remote currently blocks (empty response) because socket read waits for EOF (needs `shutdown(SHUT_WR)`).
- Size limit 7168 bypass via FD0.

---

## Strategy

Use `forage "/proc/self/fd/0"` as first line, then deliver second-stage Babuin code via stdin after b64 line. Test remote EOF signaling (half-close vs full close, timing) to make `hi` appear. Then try nested forage: injected code contains `forage "/app/flag.txt"` but flag still invalid → need wrapper to make flag valid (e.g., inject `//` comment line before flag? Not possible). Evaluate if injection can at least bypass size limit for ROP payload.

---

## Steps

1. Local: confirm `forage "/proc/self/fd/0"` with injected `babuin injected()...` works (done).
2. Remote: test 3 EOF methods (delayed send + shutdown, sendall b64+injected together, send injected as `input()` payload after).
3. Try nested forage in injected content.
4. Document.

---

## Expected Output

Remote `hi` with injected code → FD0 injection works → use for larger ROP.

---

## Abort Criteria

- All 3 EOF methods block (no `hi` after 5 sec) → injection not viable remotely.
