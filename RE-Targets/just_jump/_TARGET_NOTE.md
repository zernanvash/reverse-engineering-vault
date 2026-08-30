---
target: just_jump
sha256: 0a69a4ff143169824c885915dbe3a846c4f34685ffaa4269e8b355fc2c7104e7
format: PE64 / .NET (Unity Mono)
arch: x86-64 / CLI C# IL
bits: 64
endian: little
entry: 0x140001264
stripped: false
protections:
  pie: true
  nx: true
  canary: true
  relro: n/a
entropy_status: normal
logic_type: api-driven
confidence: high
status: unsolved
flag: ""
---

## Target Overview

`just_jump` is a Unity 64-bit Mono platformer challenge from ThryveCTF. The target consists of:
- `Game.exe`: Native 64-bit Unity bootstrapper launcher.
- `UnityPlayer.dll`: Official Unity runtime engine.
- `My project_Data/Managed/Assembly-CSharp.dll`: Core challenge C# bytecode implementing game mechanics, player physics, coin pickups, and HTTP backend verification protocol.
- `level1`: Main game scene asset containing the 10 server coins, platforms, player, and the flag sign dialogue.

## Analysis Log

### 2026-08-15 — Static Reverse Engineering & Architecture Triage

Evidence:
- GhidraMCP inspected `Game.exe` at `0x140001264`, confirming standard CRT SEH startup calling `UnityMain2` in `UnityPlayer.dll`.
- Disassembled all metadata and CIL method bodies in `Assembly-CSharp.dll`:
  - `ChallengeAPI` initializes with endpoint base `serverUrl = "https://2867-212-34-11-92.ngrok-free.app"`.
  - `StartServerSession()` sends `POST /api/session/start` with payload `{}` and receives `{"sessionId": "<token>", "success": true}`.
  - `CollectCoin(int coinId)` sends `POST /api/coin/collect` with payload `{"sessionId": sessionId, "coinId": coinId}`.
  - `RequestFlag()` sends `POST /api/finish` with payload `{"sessionId": sessionId}` and unpacks `{"success": true, "flag": "<FLAG>"}`.
  - Scene `level1` contains 10 coins (`1st coin` to `10th coin`) with `coinId` integers 1 through 10.
  - `SignInteraction` checks if `collectedCoins >= 10` before invoking `RequestFlag()`.

### 2026-08-15 — Verification Correction

Evidence:
- The former solved state contained no concrete flag or authoritative transcript.
- Direct UTF-16 extraction from the original managed backup observed the exact
  routes `/api/session/start`, `/api/session/coin`, and `/api/session/finish`.
- The earlier `/api/coin/collect` and `/api/finish` route claims were incorrect.

Decision:
- Reopened the target as unsolved.
- Execute authoritative API protocol replay as Approach 02.
- Treat local mock responses and hardcoded candidate strings as unverified.

Next action:
- Revalidate payload fields from CIL and run the corrected protocol client against
  the exact embedded host.

### 2026-08-15 — Approach 02 Failed: Embedded Backend Offline

Evidence:
- dnfile/dncil confirmed the exact API topology and JSON fields from the original
  managed backup.
- The exact embedded ngrok hostname failed DNS resolution before session creation.
- No authoritative flag response was obtained.

Decision:
- Mark Approach 02 FAILED and keep `status: unsolved`.
- Preserve the protocol solver for use if the service is restored.
- Do not accept the local mock server's hardcoded string as the flag.

Next action:
- Start a new PLAN session to investigate historical evidence, bundled backend
  material, or a replacement organizer endpoint.
