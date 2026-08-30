# Approach 01 — Static and Dynamic Reverse Engineering Analysis

**Slug**: static_and_dynamic_analysis
**Status**: SOLVED
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Ghidra MCP, Python pwntools, GDB, PDF viewer

---

## Evidence Basis

- Binary: `/home/kaizo/kapersky/pwn/sunhua/static/firmware/sunhuagate` (64-bit x86-64 ELF, unstripped, C++ OO architecture).
- Documentation: `SunHua_Gate.pdf` located in `/home/kaizo/kapersky/pwn/sunhua/static/docs/`.
- Decompilation of `SunhuaGate` singleton, `isValidSN`, `mainLoop`, `menu`, device classes (`GGDTDevice`, `TDDJDevice`, `JITODevice`), custom `cyclic_vector`, and batch parser (`readParamsStream`).

---

## Strategy

1. Decompile `main`, `SunhuaGate::getInstance()`, `SunhuaGate::mainLoop()`, `SunhuaGate::menu()`.
2. Disassemble and decompile `SunhuaGate::isValidSN` to determine valid serial number formatting rules.
3. Analyze `SunhuaGate::addDevice()`, `showDevices()`, `showDeviceState()`, `editDeviceAggregation()`, `removeDevice()`, and `readParamsStream()`.
4. Inspect constructor and global field accessors for all three device types (`GGDTDevice`, `TDDJDevice`, `JITODevice`).
5. Map out the custom `cyclic_vector<double>` container implementation.
6. Verify interactive runtime behavior and parameter batch updating protocol using Python script.

---

## Output & Verification

- Binary protocol, internal structures, serial number validation rules, device field maps, and batch updating stream format completely documented.
- Verified live process execution and stream input processing.
