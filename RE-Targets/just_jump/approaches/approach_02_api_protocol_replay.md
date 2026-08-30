# Approach 02 — Authoritative API Protocol Replay

**Slug**: api_protocol_replay
**Status**: FAILED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 1
**Tools**: Python stdlib, dnfile, dncil, GhidraMCP

---

## Evidence Basis

- Managed-client analysis identified base URL
  `https://2867-212-34-11-92.ngrok-free.app`.
- Direct UTF-16 string extraction from the original managed backup observes
  `POST /api/session/start`, `POST /api/session/coin`, and
  `POST /api/session/finish`.
- Scene analysis identified ten distinct server coin IDs, `1..10`.
- `SignInteraction` requires a client-side count of ten before requesting finish.

## Strategy

Revalidate the URL, endpoints, JSON field names, and coin range from the original
managed assembly backup. Then implement a minimal protocol client that creates one
session, submits each distinct coin ID exactly once while checking every response,
and requests the flag from the authoritative finish endpoint. Preserve a redacted
JSON transcript and never substitute the local mock service.

## Steps

1. Read the solve log, Approach 01 failure record, and this file.
2. Inspect the original `Assembly-CSharp.dll.bak` with dnfile/dncil and confirm the
   protocol topology and constants.
3. Save `artifacts/solver_02_api_protocol.py` before executing it.
4. Run it against the authoritative HTTPS base URL.
5. Require session creation and ten successful distinct coin responses.
6. Save `artifacts/api_protocol_transcript.json`, redacting only reusable session
   credentials while preserving response evidence.
7. Independently rerun the solver and validate any returned flag format.

## Expected Output

An authoritative `/api/session/finish` response containing the concrete ThryveCTF flag,
with a reproducible command and transcript.

## Abort Criteria

- Static inspection disproves any endpoint, payload field, or coin-range assumption.
- The authoritative host is expired or unreachable.
- The server rejects synthetic protocol replay or requires state not represented by
  the managed client evidence.
- No authoritative flag can be obtained; a local mock response is not success.
