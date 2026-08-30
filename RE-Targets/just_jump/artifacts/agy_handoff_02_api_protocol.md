You are receiving the implementation torch for one legal CTF reverse-engineering
challenge. Execute exactly one approach and do not guess.

## Mission packet

- Vault: `/home/kaizo/reverse-engineering-vault`
- Target: `just_jump`
- Target directory: `/home/kaizo/reverse-engineering-vault/RE-Targets/just_jump`
- Native launcher: `/home/kaizo/thryvectf/rev/just_jump/Just_Jump/Game.exe`
- Native SHA256: `0a69a4ff143169824c885915dbe3a846c4f34685ffaa4269e8b355fc2c7104e7`
- Original managed reference: `/home/kaizo/thryvectf/rev/just_jump/Just_Jump/My project_Data/Managed/Assembly-CSharp.dll.bak`
- Managed-reference SHA256: `d90ce166a2583ae1244f87f946b58cb8f670289eb2a1a9f0bd6f7764f6c6a694`
- Format: Unity Mono game, PE64 native launcher plus .NET CIL game assembly
- Current approach: `approaches/approach_02_api_protocol_replay.md`
- Expected flag format: ThryveCTF flag returned in the authoritative finish JSON;
  do not assume the hardcoded mock-server value is genuine.
- Authorization: static analysis and challenge-protocol requests to the exact
  client-embedded host are authorized. Do not target any other host.

## Read first, in order

1. `/home/kaizo/.codex/RTK.md`
2. `RE-Targets/just_jump/_SOLVE_LOG.md`
3. `RE-Targets/just_jump/approaches/approach_01_static_game_analysis_FAILED.md`
4. `RE-Targets/just_jump/approaches/approach_02_api_protocol_replay.md`
5. `RE-Targets/just_jump/_TARGET_NOTE.md`
6. `references/AGY_RE_IMPLEMENTATION_HANDOFF.md`

Start shell work with:

```bash
cd /home/kaizo/reverse-engineering-vault
source /home/kaizo/reversing-env/bin/activate
```

## Established evidence to revalidate

- Base URL: `https://2867-212-34-11-92.ngrok-free.app`
- Topology (corrected by direct UTF-16 extraction from the original backup):
  1. `POST /api/session/start` with `{}` returns `sessionId`.
  2. For each integer `coinId` from 1 through 10, exactly once, send
     `POST /api/session/coin` with `sessionId` and `coinId`.
  3. `POST /api/session/finish` with `sessionId` returns a `flag` on success.
- The older notes and `solver_api_simulator.py` used `/api/coin/collect` and
  `/api/finish`; those paths are contradicted by the original assembly and must not
  be reused.
- GhidraMCP is live at `http://127.0.0.1:8089`; current program is `Game.exe`.
  The native PE is only the Unity launcher, so managed CIL is the primary evidence.
- ghidrasql is listening at `127.0.0.1:18080` but is optional for this approach.
- The live `Assembly-CSharp.dll` was previously patched. Read only the `.bak` path
  above for managed evidence.

Known unknowns:

- Whether the temporary ngrok service is still online.
- Exact success/error response fields beyond those observed in prior notes.
- Concrete flag value.

## Tool and evidence rules

- Probe tools before relying on them. If GhidraMCP is used, make one harmless query
  and report the result. Do not claim x64dbg use unless its MCP tools are genuinely
  visible and a harmless query succeeds; x64dbg is not required for this approach.
- Validate the URL, route strings, JSON property names, and coin IDs from the
  original managed backup with `dnfile`/`dncil` or an equivalent installed reader.
- Label observed facts separately from inference.
- Never modify the original binary, its directory, or either managed DLL.
- Save all new work under `RE-Targets/just_jump/artifacts/` before execution.
- Do not install or download anything.

## Exact deliverables

- `RE-Targets/just_jump/artifacts/solver_02_api_protocol.py`
- `RE-Targets/just_jump/artifacts/api_protocol_transcript.json`
- `RE-Targets/just_jump/artifacts/agy_result_02_api_protocol.md`
- Update the approach, solve log, and target note only when evidence justifies it.

The solver must use the Python standard library, accept an optional base URL,
validate HTTP/JSON responses, stop immediately on any failed coin submission, and
print a candidate only when the authoritative finish response contains it. The
transcript must preserve status codes and response bodies but redact the reusable
session ID. It must clearly identify the contacted base URL as authoritative.

## Verification gate

- Run the solver once to implement and again independently from a clean command.
- `SOLVED` requires two successful end-to-end authoritative runs or one successful
  run plus an independently saved authoritative transcript that proves all stages.
- A local mock response, a readable string, or the existing hardcoded mock flag is
  never verification.
- If the host is offline, return `IMPLEMENTED_UNVERIFIED` and document exact network
  evidence. Do not write a flag or mark the target solved.
- Do not begin another approach.

Return the exact status format required by
`references/AGY_RE_IMPLEMENTATION_HANDOFF.md`, including files read, tools probed,
commands, observed evidence, verification output, and remaining risks.
