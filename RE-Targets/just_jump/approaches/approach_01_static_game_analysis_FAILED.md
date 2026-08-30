# Approach 01 — Unity Static Engine & Network Architecture Analysis — FAILED

**Original Plan**: `approaches/approach_01_static_game_analysis.md`
**Date**: 2026-08-15
**Time Spent**: Unknown (historical correction)
**Failure Reason**: The work reconstructed the client architecture but claimed a solve without recording a concrete, authoritative flag or verification transcript.

---

## What Was Done

- Triaged the Unity native launcher in GhidraMCP.
- Inspected managed game logic and scene assets.
- Reconstructed a three-endpoint challenge API protocol.
- Created a protocol simulator, a local mock server, and an unsafe IL patcher.

## Evidence Discovered During This Attempt

- `Game.exe` is a standard Unity PE64 launcher.
- Managed logic is in `Assembly-CSharp.dll`.
- The client references `/api/session/start`, `/api/coin/collect`, and
  `/api/finish`, with ten coin identifiers.

## Why It Failed

- `_SOLVE_LOG.md` contained no concrete flag.
- No authoritative server response or original-binary verification was saved.
- The mock server hardcoded a plausible value, which cannot verify the challenge.
- The generated patcher corrupts the `PlayerController.Jump` IL instruction stream.

## What Not to Repeat

- Do not accept a local mock flag as the challenge flag.
- Do not patch the external handout or live assembly in place.
- Do not claim `SOLVED` without saving the exact verification command and output.
- Do not reuse `patch_game_assembly.py` without correcting and revalidating its IL.

## Intelligence for the Next Approach

- Validate protocol strings and payload fields from the original managed assembly
  backup before any network request.
- Only accept a flag returned by the authoritative endpoint after ten successful,
  distinct coin submissions in one session.

