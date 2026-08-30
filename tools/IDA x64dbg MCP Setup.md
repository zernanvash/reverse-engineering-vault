# IDA Pro MCP and x64dbg MCP Setup

Last verified: 2026-08-14

## Codex registrations

- `ida-pro-mcp@mrexodia` is installed globally from `mrexodia/codex-marketplace`.
- The plugin supplies an `idalib` stdio MCP server using `uv run idalib-mcp --stdio` and the bundled `idapython` skill.
- `x64dbg` is registered globally as Streamable HTTP at `http://172.19.0.1:3000/mcp`.
- Inspect registrations with:

```bash
rtk codex plugin marketplace list
rtk codex plugin list
rtk codex mcp list
```

Restart Codex or open a new Codex session after changing plugin or MCP configuration. The current session does not dynamically gain newly installed tools.

## IDA Pro MCP

Upstream: <https://github.com/mrexodia/ida-pro-mcp>

The Codex side is installed. A compatible IDA Pro/idalib installation was not found on the currently mounted `C:`, `D:`, or `G:` drives or common Linux locations. IDA Pro 8.3+ is required; upstream recommends IDA 9 and does not support IDA Free.

After installing licensed IDA Pro with idalib, activate idalib globally using the script shipped with that IDA installation. Example for IDA 9.3 on Windows:

```powershell
uv run "C:\Program Files\IDA Professional 9.3\idalib\python\py-activate-idalib.py"
```

Then restart Codex and verify that the `idalib` MCP server initializes. Headless use opens a target through `idb_open`; every later tool call uses the returned database/session ID.

To update the Codex plugin later:

```bash
rtk codex plugin marketplace upgrade mrexodia
rtk codex plugin remove ida-pro-mcp@mrexodia
rtk codex plugin add ida-pro-mcp@mrexodia
```

## x64dbg MCP

Upstream: <https://github.com/SetsunaYukiOvO/x64dbg-mcp>

Installed plugin release: `v1.0.10`

Compatible debugger release: `2026.05.27`

| Architecture | Debugger | Plugin |
|---|---|---|
| x64 | `G:\ReverseEngineeringTools\x64dbg-2026.05.27\x64\x64dbg.exe` | `G:\ReverseEngineeringTools\x64dbg-2026.05.27\x64\plugins\x64dbg_mcp.dp64` |
| x86 | `G:\ReverseEngineeringTools\x64dbg-2026.05.27\x32\x32dbg.exe` | `G:\ReverseEngineeringTools\x64dbg-2026.05.27\x32\plugins\x32dbg_mcp.dp32` |

SHA-256:

- `x64dbg_mcp.dp64`: `60f62fa9d1a6131a904f9d26606c300496d45fb1fce9019dcd206d2b905ac525`
- `x32dbg_mcp.dp32`: `b976e4cb257ee4c580865628b639d0684617e9011d712186d4280f732a0a060a`

Each architecture has `plugins\x64dbg-mcp\config.json`. The server binds only to the Windows-side WSL adapter at `172.19.0.1:3000` and starts automatically when the plugin loads. The persistent Windows firewall rule `x64dbg MCP (WSL only)` permits only `172.19.0.0/20` to connect to that local address and port. Conservative permissions remain enabled:

- Memory writes: disabled
- Register writes: disabled
- Script execution: disabled
- Breakpoint modification: enabled

Open only one of x64dbg or x32dbg at a time because both configurations use port 3000. Once the debugger is open, verify from WSL:

```bash
powershell.exe -NoProfile -Command "Get-NetTCPConnection -LocalPort 3000 -State Listen"
curl -sS -X POST http://172.19.0.1:3000/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"mcp-check","version":"1.0"}}}'
```

If auto-start fails, use `Plugins -> MCP Server -> Start MCP HTTP Server`. Reconnect or start a new Codex session after the server is running.

Only opt into memory/register writes or script execution for a specific challenge after reviewing the target and threat model. Keep the listener limited to the Windows-side WSL adapter and retain the subnet-scoped firewall rule.

The older `G:\HackForGov2025\x64\release` bundle is not compatible with x64dbg-mcp v1.0.10: its `x64bridge.dll` does not export `DbgUpdateGui`, producing Windows loader error 127. The incompatible test copies were removed; use the compatible `G:\ReverseEngineeringTools\x64dbg-2026.05.27` installation above.

The WSL adapter address and subnet can change after a Windows/WSL networking reconfiguration. If `/etc/resolv.conf` no longer reports `172.19.0.1`, update both plugin configs, the `x64dbg` URL in `~/.codex/config.toml`, and the scoped Windows firewall rule before reconnecting.
