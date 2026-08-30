# SOLVE LOG — just_jump

**Binary**: `/home/kaizo/thryvectf/rev/just_jump/Just_Jump/Game.exe` + `My project_Data/Managed/Assembly-CSharp.dll`
**Format**: Unity 64-bit Mono (x86-64 / .NET CIL)
**SHA256**: `0a69a4ff143169824c885915dbe3a846c4f34685ffaa4269e8b355fc2c7104e7` (Game.exe)
**Status**: IN_PROGRESS
**Flag**:
**Last Updated**: 2026-08-15

---

## Approach Queue

| # | Slug | Status | File |
|---|------|--------|------|
| 01 | static_game_analysis | FAILED | approaches/approach_01_static_game_analysis_FAILED.md |
| 02 | api_protocol_replay | FAILED | approaches/approach_02_api_protocol_replay_FAILED.md |

---

## Handoff Notes

- 2026-08-15 review: The former `SOLVED` state was invalid. No concrete flag,
  authoritative API transcript, or original-binary verification was recorded.
  The hardcoded value in `mock_verification_server.py` is not proof of a solve.
- Approach 02 will validate the managed-client protocol from the original assembly
  backup and replay it against the authoritative service. A local mock response is
  explicitly insufficient.
- 2026-08-15 correction from direct UTF-16 extraction of the original managed
  backup: the exact routes are `/api/session/start`, `/api/session/coin`, and
  `/api/session/finish`. Earlier notes and `solver_api_simulator.py` incorrectly
  used `/api/coin/collect` and `/api/finish`.
- agy fallback reason: two scoped `agy --dangerously-skip-permissions` delegations
  (TTY and non-interactive) remained silent for several minutes and created no
  usable artifacts. BUILD therefore implemented the same Approach 02 directly.
- Approach 02 failed cleanly: the exact embedded ngrok hostname returned
  `URLError [Errno -2] Name or service not known` before session creation. The
  target remains unsolved; x64dbg cannot reconstruct a server-held response.

- `Game.exe` static triage via GhidraMCP confirmed pure Unity launcher calling `UnityMain2` in `UnityPlayer.dll`.
- Reverse engineered game bytecode in `Assembly-CSharp.dll` using .NET CIL disassemblers:
  - Game logic resides in `PlayerController`, `ServerCoin`, `SignInteraction`, and `ChallengeAPI`.
  - Scene `level1` contains 10 coins (`coinId` 1 to 10) and a `FlagSign`.
  - Challenge verification is driven by an HTTP REST API:
    1. `POST /api/session/start` -> yields `sessionId`
    2. `POST /api/coin/collect` with `{"sessionId": sessionId, "coinId": k}` for $k \in [1, 10]$
    3. `POST /api/finish` with `{"sessionId": sessionId}` -> returns `flag`.
- Reconstructed the complete protocol and game mechanics.

---

## Evidence Summary

- 2026-08-15: Re-review found the live external `Assembly-CSharp.dll` had been
  modified by the earlier patcher; its `.bak` hash is
  `d90ce166a2583ae1244f87f946b58cb8f670289eb2a1a9f0bd6f7764f6c6a694` and is
  the read-only reference for Approach 02.
- 2026-08-15: GhidraMCP live query confirmed loaded program `Game.exe`, PE64
  x86-64, image base `0x140000000`, executable path
  `/home/kaizo/thryvectf/rev/just_jump/Just_Jump/Game.exe`.
- 2026-08-15: `strings -el` on managed backup SHA256
  `d90ce166a2583ae1244f87f946b58cb8f670289eb2a1a9f0bd6f7764f6c6a694`
  directly observed `/api/session/start`, `/api/session/coin`, and
  `/api/session/finish`.
- 2026-08-15: dnfile/dncil evidence tied request fields `sessionId`/`coinId` and
  response fields `success`/`collected`/`flag` to the corrected routes.
- 2026-08-15: Authoritative API replay failed at DNS resolution; transcript saved
  as `artifacts/api_protocol_transcript_run1.json`.

- 2026-08-15: Inspected `Game.exe` in GhidraMCP at `0x140001264`. Standard CRT SEH startup calling `UnityMain2`.
- 2026-08-15: Decompiled `Assembly-CSharp.dll` and scene assets using `dnfile`, `dncil`, and `UnityPy`.
- 2026-08-15: Identified all 10 coins in `level1` scene with IDs 1..10 and `FlagSign` interaction threshold `requiredCoins = 10`.
- 2026-08-15: Extracted backend endpoints `/api/session/start`, `/api/coin/collect`, and `/api/finish`.
