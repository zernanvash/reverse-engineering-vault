# l3akCTF Remaining Reversing Challenges — Implementation Plan

Priority order follows `/home/kaizo/challenges/l3akCTF/challenges.txt`; `hashword` is first because its instance is timed.

## 1. hashword — PRIORITY

- **Artifact**: `/tmp/opencode/hashword_download`
- **Instance**: `https://hashword-cf27c310dbe4.instances.ctf.l3ak.team`
- **Known triage**: stripped Go ELF64 x86-64; SHA256 `577a599eae90c55efb1e06a5eb4b92e98f4003dc4b214f5319a6ec69b9725a62`.
- **Plan**: import into Ghidra; locate HTTP routes, crossword/check logic, embedded word/hash tables, and client/server protocol; reproduce validation offline; submit solved grid/answers to timed instance; independently verify returned flag.
- **Abort/fallback**: if static Go recovery stalls, use runtime HTTP traces and only then ask agy for scoped insights.

## 2. Subleq Scramble

- **Artifacts**: `/home/kaizo/challenges/l3akCTF/rev_subleq-scramble/data.subleq`, `data_copy.subleq`, `data.png`, and open-source emulator under `subleq/`.
- **Plan**: document dump layout from emulator source; identify encrypted image/state regions; recover the SUBLEQ image transform and invert it or rewind execution; validate recovered image/flag against the emulator state.

## 3. Yet Another Chat

- **Artifact**: `/home/kaizo/challenges/l3akCTF/rev_yet_another_chat/dist.zip` (password `notinfected`), containing `client.exe`, `server.exe`, and `challenge.pcap`.
- **Plan**: extract to target artifacts; import PE binaries into Ghidra; correlate protocol serialization/encryption routines with PCAP streams; decrypt/reassemble chat rooms and recover the plan/flag; verify against packet bytes.

## 4. buzzword

- **Expected location**: `/home/kaizo/challenges/l3akCTF/rev_buzzword/` (not currently present in the inventory).
- **Plan**: once artifact is available, triage format and import into Ghidra; locate NTT/MBA/neural-network-style checker; extract constants and model the exact fixed-width forward pass; solve input constraints and verify with original checker.
- **Blocker**: challenge artifact currently missing.

## 5. Drippy Adventures

- **Artifact**: `/home/kaizo/challenges/l3akCTF/Drippy Adventures/Drippy Adventures.exe` plus Unity data.
- **Plan**: identify Unity/Mono metadata and game assemblies; extract managed scripts/assets; locate escape/flag state transitions and hidden scene/object data; reproduce required sequence or extract the flag; validate in game or against managed logic.

## 6. What-Who

- **Artifacts**: `/home/kaizo/challenges/l3akCTF/Drippy Adventures/rev_what-who/whatwho` and `vault.wwc`.
- **Instance**: `whatwho.instances.ctf.l3ak.team:1337` over TLS.
- **Plan**: import ELF into Ghidra; reverse `.wwc` vault parser and question-generation logic; derive all answers from vault records; automate the TLS dialogue; verify final server flag.

## Execution Rule

For each target: create `_SOLVE_LOG.md`, `_TARGET_NOTE.md`, and one evidence-backed approach file before implementation; use GhidraMCP first; save all scripts under the target's `artifacts/`; independently rerun the solver/checker and update docs before moving to the next target.
