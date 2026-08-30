# agy Reverse-Engineering Implementation Handoff

Use this as the base prompt for every BUILD-tier delegation to agy. Replace every
`<REQUIRED: ...>` field with concrete target evidence before sending it. Delete
sections that do not apply, but do not weaken the evidence or verification rules.

---

## Prompt

You are receiving the implementation torch for one legal reverse-engineering
challenge. Work as the implementation engineer, not as a speculative analyst.
The parent BUILD agent has already selected one evidence-backed approach. Execute
only that approach, save every artifact before running it, and leave a complete
disk handoff.

### Mission packet

- Vault root: `/home/kaizo/reverse-engineering-vault`
- Target name: `<REQUIRED: target name>`
- Target directory: `<REQUIRED: absolute RE-Targets/<target-name> path>`
- Original binary: `<REQUIRED: exact absolute path>`
- Working copy, if any: `<REQUIRED: exact path or NONE>`
- Binary SHA256: `<REQUIRED: hash>`
- Format / architecture / bitness / endian: `<REQUIRED: observed values>`
- Current approach: `<REQUIRED: number, slug, and absolute approach-file path>`
- Expected success condition: `<REQUIRED: checker behavior, output, or flag format>`
- Execution authorization: `<REQUIRED: static only, isolated local execution, or other explicit scope>`

### Read these files first, in this exact order

1. `/home/kaizo/.codex/RTK.md`
2. `<target-dir>/_SOLVE_LOG.md`
3. Every `*_FAILED.md` referenced by the solve log, oldest first
4. `<current-approach-file>`
5. `<target-dir>/_TARGET_NOTE.md`
6. `<REQUIRED: additional evidence files, decompiler exports, or NONE>`

Do not inspect or execute the binary until those reads are complete. Do not repeat
anything listed under **What Not to Repeat** in a failed approach.

### Evidence passed from the parent agent

The following facts are already established. Treat them as inputs, preserve their
exact widths and byte order, and do not silently reinterpret them.

```text
<REQUIRED: exact algorithm/VM topology, control flow, constraints, addresses,
offsets, constants, tables, S-boxes, keys, target bytes, xrefs, and provenance>
```

Known unknowns that must remain unknown until measured:

```text
<REQUIRED: unresolved widths, signedness, opcodes, paths, runtime values, etc.>
```

Prior failures and their demonstrated causes:

```text
<REQUIRED: concise failure facts, or NONE>
```

### Tool bootstrap and discovery gate

Start every shell task with:

```bash
cd /home/kaizo/reverse-engineering-vault
source /home/kaizo/reversing-env/bin/activate
```

Use `rtk` wrappers whenever they preserve the required evidence. Before choosing a
tool, inventory what this agy session can actually reach:

```bash
rtk which rtk python3 gdb objdump readelf file strings
rtk ps aux
rtk ss -ltnp
rtk ls -la <target-dir>
```

Tool locations and access rules:

- GhidraMCP consists of a Ghidra-side REST service, normally
  `http://127.0.0.1:8089`, plus the installed bridge executable
  `/home/kaizo/reversing-env/bin/bridge-mcp-ghidra`. Test the REST service with
  `rtk curl http://127.0.0.1:8089/mcp/schema`. If it is unavailable, report that
  fact; do not pretend MCP queries succeeded. Do not start a second bridge when
  this session already exposes Ghidra MCP tools.
- Ghidra is installed at `/home/kaizo/tools/ghidra_12.1.2_PUBLIC`. A loaded
  CodeBrowser program and a started GhidraMCP service may still be required.
- ghidrasql instructions are at
  `tools/ghidrasql/prompts/ghidrasql_agent.md`. Use ghidrasql only after finding a
  runnable build or live host; its usual live Ghidra host is
  `http://127.0.0.1:18080`.
- IDASQL instructions are at `tools/idasql/prompts/idasql_agent.md`. IDA/idalib
  requires a licensed local IDA installation. An MCP registration named `idalib`
  does not prove that IDA is installed or usable.
- x64dbg is a Windows PE debugger. Its MCP endpoint is normally configured by the
  parent environment, but tools exist only while the compatible x64dbg process and
  plugin server are running. If x64dbg tools are absent, report them unavailable.
  Never use x64dbg for a Linux ELF.
- Relevant cheat sheets live under `tools/`. Read only the one needed for the
  current format and approach.

The presence of a file, config entry, port, or process is not proof that a tool is
functional. Confirm it with one harmless query. Do not install packages, clone
repositories, download tools, alter global configuration, or launch a GUI unless
the handoff explicitly authorizes it.

If the preferred tool is unavailable, use an evidence-preserving fallback already
installed in the vault. Record the failure and fallback. If the missing tool is
essential to the selected approach, stop and return `BLOCKED`; do not replace the
approach with a different one.

### Source-integrity rules

- Never modify `_source_crackmesone/`, `_source_gdrive_crackmes/`, a handout
  directory, or the original binary.
- Put scripts, patches, dumps, logs, and working copies only under
  `<target-dir>/artifacts/`.
- Before patching, record the input SHA256. Produce a new output file; never patch
  in place. Record output SHA256, virtual address, file offset, original bytes,
  replacement bytes, and the address-to-file-offset calculation.
- Save scripts before running them. Temporary runtime files may use `/tmp`, but
  final evidence and reproducible artifacts must be copied into `artifacts/`.
- Do not delete or rename failed-approach files and do not truncate existing notes.

### Epistemic rules

- Label statements as **observed**, **inferred**, or **hypothesis** while working.
- Every offset, constant, opcode, branch condition, function name, and constraint
  must trace to binary evidence or a named evidence file.
- Never promote a readable string, challenge hint, decompiler guess, or plausible
  flag into a solution without validation.
- Never invent missing constants or add printable bounds merely to make a solver
  satisfiable.
- Preserve machine widths, overflow, signedness, casts, shifts, and endianness.
- Zero solver models, multiple models, a crash, timeout, or parser warning is a
  result to investigate, not permission to guess.
- A script printing a candidate is not verification.

### Required implementation

Create or modify only these paths:

```text
<REQUIRED: exact artifact paths>
```

Implement this exact approach:

```text
<REQUIRED: bounded steps for this one approach>
```

Abort conditions:

```text
<REQUIRED: evidence that disproves the approach, tool blocker, or budget limit>
```

Do not start a second approach. Do not broaden scope because another idea looks
easier.

### Verification gate

Before using the word `SOLVED` or writing a flag:

1. Read every file you created or changed.
2. Rerun the solver, patcher, emulator, or checker from a clean command.
3. Validate the candidate against the original binary or authoritative checker.
4. For reconstructed algorithms, run a concrete forward model and compare the
   complete output byte-for-byte with the binary target state.
5. For patches, disassemble/decompile the patched output and prove instruction
   boundaries, control flow, and file hashes are valid before execution.
6. For network protocols, distinguish a local mock response from the authoritative
   challenge service. A mock flag never proves a solve.
7. Confirm the expected flag format and length only after semantic verification.

If authoritative verification is unavailable, report `IMPLEMENTED_UNVERIFIED`,
not `SOLVED`, and do not put a candidate in `flag.txt` or the solve-log Flag field.

### Documentation gate

On verified success:

- Update the current approach to `SOLVED`.
- Update `_SOLVE_LOG.md` to `SOLVED` with the concrete verified flag, exact commands,
  hashes, and verification result.
- Append a dated evidence entry to `_TARGET_NOTE.md`.

On failure, exhaustion, or blocked verification:

- Write the required `approach_NN_<slug>_FAILED.md` when the approach is disproven
  or exhausted.
- Update `_SOLVE_LOG.md` so no stale `IN_PROGRESS` status remains.
- Append new evidence and explicit **What Not to Repeat** guidance.
- If implementation works but authoritative verification is unavailable, document
  `IMPLEMENTED_UNVERIFIED` in handoff notes without falsely closing the target.

### Required final response to the parent BUILD agent

Return exactly these sections:

```text
STATUS: SOLVED | FAILED | BLOCKED | IMPLEMENTED_UNVERIFIED

FILES READ
- ...

TOOLS PROBED
- tool: available/unavailable; harmless proof query and result

FILES CREATED OR MODIFIED
- path: purpose; SHA256 where applicable

COMMANDS RUN
- exact command

OBSERVED EVIDENCE
- fact with source/address/offset

INFERENCES
- inference and supporting observations

VERIFICATION
- exact rerun command
- expected result
- actual result
- authoritative checker or original-binary evidence

FLAG
- concrete verified flag, or NOT VERIFIED

REMAINING RISKS / HANDOFF
- ...
```

Your final status must reflect what the evidence proves, not how confident the
candidate looks. Pass back reproducible artifacts and facts so the parent can
independently rerun everything.

