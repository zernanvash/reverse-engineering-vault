# Approach 02 — Authoritative API Protocol Replay — FAILED

**Original Plan**: `approaches/approach_02_api_protocol_replay.md`
**Date**: 2026-08-15
**Time Spent**: ~30 min
**Failure Reason**: The exact ngrok host embedded in the original managed assembly no longer resolves in DNS, so no authoritative session can be created.

---

## What Was Done

1. Reopened the falsely solved target and removed the placeholder flag.
2. Confirmed the loaded native `Game.exe` through live GhidraMCP.
3. Revalidated the original managed backup SHA256.
4. Built and ran a CIL evidence extractor using dnfile and dncil.
5. Corrected the old route claims from `/api/coin/collect` and `/api/finish` to
   `/api/session/coin` and `/api/session/finish`.
6. Attempted two scoped agy delegations. Both remained silent and created no files,
   so BUILD used the documented direct-implementation fallback.
7. Saved and reviewed an authoritative protocol client before executing it.
8. Contacted only the exact embedded base URL; DNS resolution failed before the
   first request reached the service.

### Commands Run

```bash
rtk curl http://127.0.0.1:8089/get_current_program_info

rtk strings -el '/home/kaizo/thryvectf/rev/just_jump/Just_Jump/My project_Data/Managed/Assembly-CSharp.dll.bak' \
  | rtk rg -n 'ngrok|api/session|api/coin|api/finish'

source /home/kaizo/reversing-env/bin/activate
rtk python3 RE-Targets/just_jump/artifacts/extract_02_managed_protocol.py \
  --output RE-Targets/just_jump/artifacts/managed_protocol_evidence.txt

source /home/kaizo/reversing-env/bin/activate
rtk python3 RE-Targets/just_jump/artifacts/solver_02_api_protocol.py \
  --transcript RE-Targets/just_jump/artifacts/api_protocol_transcript_run1.json
```

Authoritative execution result:

```text
[-] URLError: <urlopen error [Errno -2] Name or service not known>
```

### Scripts and Evidence

- `artifacts/extract_02_managed_protocol.py` — extracts relevant CIL with resolved
  strings and metadata token names.
- `artifacts/managed_protocol_evidence.txt` — captured managed evidence from the
  original backup.
- `artifacts/solver_02_api_protocol.py` — strict protocol client using the corrected
  routes and response validation.
- `artifacts/api_protocol_transcript_run1.json` — authoritative base URL and exact
  DNS failure evidence.

## Evidence Discovered During This Attempt

- Original managed backup SHA256:
  `d90ce166a2583ae1244f87f946b58cb8f670289eb2a1a9f0bd6f7764f6c6a694`.
- `ChallengeAPI..ctor` at managed RVA `0x22ac` loads
  `https://2867-212-34-11-92.ngrok-free.app`.
- `<StartServerSession>d__18.MoveNext` uses `/api/session/start` and `{}`.
- `<CollectCoinRequest>d__20.MoveNext` creates a request containing fields
  `sessionId` and `coinId`, then uses `/api/session/coin`.
- `<FinishRequestCoroutine>d__22.MoveNext` creates a request containing
  `sessionId`, then uses `/api/session/finish`.
- Coin responses consume `success` and `collected`; finish responses consume
  `success` and `flag`.
- The exact authoritative hostname returned DNS `EAI_NONAME`/`Errno -2` on
  2026-08-15.

## Why It Failed

The client contains only a temporary ngrok hostname. That hostname has expired or
been removed. Because the flag is returned by the backend after server-side session
validation, local replay cannot yield authoritative output while the host is gone.

## What Not to Repeat

- Do not retry `/api/coin/collect` or `/api/finish`; those routes are not in the
  original assembly.
- Do not treat `mock_verification_server.py` or its hardcoded string as verification.
- Do not use x64dbg expecting it to recover a flag stored only by the offline server.
- Do not rerun the API client until DNS for the embedded host resolves or an
  organizer supplies a replacement backend.

## Intelligence for the Next Approach

- Investigate provenance of the hardcoded mock-server string and any historical
  terminal, game, packet-capture, or writeup evidence without assuming it is real.
- Search challenge resources for a backend source bundle, deployment metadata, or
  alternate/current endpoint.
- If organizers restore the exact service, rerun
  `artifacts/solver_02_api_protocol.py`; its topology is now CIL-backed.

