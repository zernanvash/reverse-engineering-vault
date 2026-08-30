# SQL Binary Querying Cheat Sheet (idasql, ghidrasql & libxsql)

A comprehensive reference for querying IDA Pro and Ghidra binary databases using standard SQL via `libxsql`, `idasql`, and `ghidrasql`.

---

## 1. Overview & Architecture

**Why SQL for Reverse Engineering?**
Traditional reverse engineering requires complex scripting APIs (IDAPython, Ghidra Java/Python API, r2pipe). `libxsql` exposes disassembly, decompilation, cross-references, strings, and types as standard SQLite virtual tables. Any script, pipeline, or AI agent can inspect, search, and annotate binaries with standard SQL queries without proprietary SDK knowledge.

```text
+-----------------------+     +------------------------+
|  IDA Pro Database     |     | Ghidra Program DB      |
|  (.idb / .i64)        |     | (LibGhidraHost 18080)  |
+-----------+-----------+     +-----------+------------+
            |                             |
            v                             v
     +--------------+              +--------------+
     |   IDASQL     |              |  ghidrasql   |
     +------+-------+              +------+-------+
            |                             |
            +------------+----------------+
                         |
                         v
                 +---------------+
                 |   libxsql     |  (C++17 SQLite VTable Engine)
                 +---------------+
                         |
                         v
               Standard SQL Interface
        (SELECT, UPDATE, JOIN, GROUP BY)
```

- **[libxsql](https://github.com/0xeb/libxsql)** (`tools/libxsql`): Core C++17 library providing SQLite virtual tables, HTTP thinclient, constraint pushdown, and graph algorithms.
- **[idasql](https://github.com/allthingsida/idasql)** (`tools/idasql`): IDA Pro plugin and standalone CLI. Exposes 30+ virtual tables covering functions, xrefs, strings, decompilation, structures, and types. Supports reading and **writing** (renaming, retyping, adding decompilation comments, applying struct offsets).
- **[ghidrasql](https://github.com/0xeb/ghidrasql)** (`tools/ghidrasql`): Ghidra plugin and standalone CLI interface. Exposes Ghidra program databases via `LibGhidraHost` extension over HTTP or headless.

---

## 2. SQL Virtual Table Reference

### Core Program & Function Tables

| Table | Column Summary | Key Use Case |
|---|---|---|
| `funcs` | `addr`, `name`, `size`, `end_addr`, `flags`, `ordinal` | Find functions by name, size range, or boundary addresses. |
| `xrefs` | `from_addr`, `to_addr`, `type`, `is_call`, `is_data` | Find caller/callee graphs and references to sensitive APIs or constants. |
| `strings` | `addr`, `str`, `length`, `type` | Locate plain-text keys, flags, hardcoded paths, or error messages. |
| `imports` | `addr`, `module`, `name`, `ordinal` | Scan imported DLL/SO functions (e.g. `VirtualAlloc`, `IsDebuggerPresent`). |
| `exports` | `addr`, `name`, `ordinal` | List entry points and exported routines in shared libraries. |

### Disassembly & Decompilation Tables

| Table | Column Summary | Key Use Case |
|---|---|---|
| `disasm` | `addr`, `disasm`, `mnemonic`, `bytes`, `size` | Search for specific assembly instructions, XOR operations, or byte patterns. |
| `decomp` | `addr`, `func_addr`, `c_code`, `line_num` | Query decompiled C pseudo-code across the entire binary. |
| `decomp_lvars` / `function_locals` | `local_id`, `func_addr`, `name`, `type`, `size` | Inspect and update local variable names and types. |

### Type & Structure Tables

| Table | Column Summary | Key Use Case |
|---|---|---|
| `types` | `name`, `type_decl`, `size` | Find custom structures, enums, and typedef definitions. |
| `struct_members` | `struct_name`, `offset`, `field_name`, `field_type` | Inspect structure offsets and layout configurations. |

### System & Diagnostic Tables

| Table | Column Summary | Key Use Case |
|---|---|---|
| `sql_capabilities` | `feature`, `status`, `description` | Self-describing system feature table. |
| `runtime_settings` | `key`, `value` | Read/write operational settings (e.g., decompiler preferences, logging). |

---

## 3. IDASQL Usage (`tools/idasql`)

### Standalone Headless CLI

Run SQL queries directly against an IDA database (`.idb` / `.i64`) without opening the GUI:

```bash
# Execute a single SQL query against an IDB file
idasql -s sample.i64 -q "SELECT addr, name, size FROM funcs WHERE size > 500 ORDER BY size DESC LIMIT 10"

# Interactive REPL session
idasql -s sample.i64 -i

# Export string references to CSV
idasql -s sample.i64 -q "SELECT hex(addr) AS address, str FROM strings WHERE str LIKE '%FLAG%'" --format csv
```

### IDA Pro GUI Plugin

1. Copy built `idasql.dll` / `idasql.so` into IDA's `plugins/` folder.
2. In IDA Pro, select `idasql` from the command dropdown at the bottom of the window (or press `Alt+F7`).
3. Type raw SQL queries directly in the CLI prompt:
   ```sql
   idasql> SELECT name, hex(addr) FROM funcs WHERE name LIKE '%crypto%'
   ```

### Writable Annotations in IDASQL

IDASQL allows modifying the database directly via `UPDATE` statements:

```sql
-- Rename a function by address
UPDATE funcs SET name = 'validate_user_flag' WHERE addr = 0x401500;

-- Rename a local variable using its canonical local_id
UPDATE decomp_lvars SET name = 'user_input_buf' WHERE local_id = '0x401500:var_20';

-- Retype a variable
UPDATE decomp_lvars SET type = 'char *' WHERE local_id = '0x401500:var_20';
```

---

## 4. ghidrasql Usage (`tools/ghidrasql`)

### Prerequisites & Setup
1. Build and install `LibGhidraHost` extension into Ghidra:
   ```bash
   cd tools/ghidrasql/libghidra/ghidra-extension
   gradle installExtension -PGHIDRA_INSTALL_DIR=/path/to/ghidra_dist
   ```
2. In Ghidra CodeBrowser: **File -> Configure -> Ghidra Core -> Enable LibGhidraHostPlugin**.
3. Start the server from **Tools -> libghidra Host -> Start Server...** (default port `18080`).

### Querying via `ghidrasql` CLI

```bash
# Query live Ghidra session via HTTP host
ghidrasql --url http://127.0.0.1:18080 -q "SELECT COUNT(*) FROM funcs"

# Find references to a sensitive string
ghidrasql --url http://127.0.0.1:18080 -q "SELECT f.name, x.from_addr FROM xrefs x JOIN funcs f ON x.from_addr >= f.addr AND x.from_addr < f.end_addr WHERE x.to_addr = 0x403018"

# Query local variables for decompiled functions
ghidrasql --url http://127.0.0.1:18080 -q "SELECT local_id, name, type FROM decomp_lvars WHERE func_addr = 0x401120"
```

---

## 5. Practical SQL Reverse Engineering Cookbook

### 1. Find Crypto & Validation Candidates
Look for functions containing suspicious XOR instructions or mathematical loops:

```sql
SELECT DISTINCT f.addr, f.name, f.size
FROM funcs f
JOIN disasm d ON d.addr >= f.addr AND d.addr < f.end_addr
WHERE d.mnemonic = 'xor' AND d.disasm NOT LIKE '%eax, eax%' AND d.disasm NOT LIKE '%rbx, rbx%'
ORDER BY f.size DESC;
```

### 2. Trace Call Paths to Sensitive APIs
Find all functions that call string manipulation or memory allocation functions:

```sql
SELECT f_caller.name AS caller, f_callee.name AS callee, hex(x.from_addr) AS call_site
FROM xrefs x
JOIN funcs f_caller ON x.from_addr >= f_caller.addr AND x.from_addr < f_caller.end_addr
JOIN funcs f_callee ON x.to_addr = f_callee.addr
WHERE f_callee.name IN ('strcmp', 'strncmp', 'memcmp', 'ptrace', 'IsDebuggerPresent')
ORDER BY f_caller.name;
```

### 3. Locate Hardcoded Secrets & Constants
Query strings cross-referenced by functions:

```sql
SELECT hex(s.addr) AS string_addr, s.str, f.name AS referenced_in_func
FROM strings s
JOIN xrefs x ON x.to_addr = s.addr
JOIN funcs f ON x.from_addr >= f.addr AND x.from_addr < f.end_addr
WHERE s.str LIKE '%pass%' OR s.str LIKE '%key%' OR s.str LIKE '%flag%' OR s.str LIKE '%HTB%';
```

---

## 6. AI Agent Integration Prompts

Agent prompt runbooks are bundled in the tools:
- `tools/idasql/prompts/idasql_agent.md`
- `tools/ghidrasql/prompts/ghidrasql_agent.md`
- `tools/ghidrasql/install-prompt.md`

When prompting an AI agent to analyze a binary via SQL:
```text
"Use IDASQL / ghidrasql to inspect the loaded binary database. Query the 'funcs' table for routines matching '%check%' or '%valid%', list their decompiled variable structures from 'decomp_lvars', and rename suspicious variables to reflect their inferred role."
```

---

## Related Links
* [Reverse Engineering Playbook](../Reverse%20Engineering%20Playbook.md)
* [IDA Pro Cheat Sheet](IDA%20Pro%20Cheat%20Sheet.md)
* [Ghidra Cheat Sheet](Ghidra%20Cheat%20Sheet.md)
* [Reversing CLI Tools Cheat Sheet](Reversing%20CLI%20Tools%20Cheat%20Sheet.md)
