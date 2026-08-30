# SunHua Gate (`sunhuagate`) Firmware — Reverse Engineering & Technical Analysis Report

**Target Binary**: `/home/kaizo/kapersky/pwn/sunhua/static/firmware/sunhuagate`  
**Vendor / Developer**: 孙辉茶 Advanced Technologies Company (SunHua Tea Tech)  
**Product Name**: SunHua Gate Gateway Management Firmware  
**Firmware Version**: `v2.4.88-build.137`  
**SHA-256 Hash**: `cd0a9eea81f201dfb77b57b389d12ff9d659d14d72742ea3bf32ab7e060362cd`  

---

## 1. Executive Summary & Binary Metadata

The `sunhuagate` binary is an x86-64 ELF executable functioning as the firmware CLI daemon for the **SunHua Gate** IoT / Enterprise Monitoring Gateway. The system provides life-cycle management, device aggregation, status telemetry reporting, and batch parameter updates for three specialized corporate monitoring devices (`GGDT`, `TDDJ`, and `JITO`).

### Binary Technical Specifications & Security Protections

| Property | Value |
| :--- | :--- |
| **File Format** | ELF 64-bit LSB PIE executable (x86-64) |
| **Interpreter** | `/lib64/ld-linux-x86-64.so.2` |
| **Language / Standard** | C++17 (`std::string`, `std::map`, `std::vector`, `ostringstream`, C++ lambdas) |
| **Symbol Status** | **Unstripped** (Full function and type symbols present) |
| **RELRO** | Full RELRO (Global Offset Table is read-only) |
| **Stack Protection** | Canary found (`__stack_chk_fail`) |
| **NX Protection** | NX enabled (Non-executable stack) |
| **PIE Protection** | PIE enabled (Position Independent Executable) |

---

## 2. Architecture & Design Patterns

The architecture of `sunhuagate` follows modern C++ object-oriented design patterns:

```mermaid
classDiagram
    class SunhuaGate {
        -static singleton: SunhuaGate*
        -devices: map~string, Device*~
        +getInstance() SunhuaGate*
        +mainLoop()
        +menu()
        +isValidSN(sn: string&, out_sn: SN*) bool
        +showDevices()
        +showDeviceState()
        +addDevice()
        +editDeviceAggregation()
        +removeDevice()
        +readParamsStream()
    }

    class Device {
        <<abstract>>
        #sn: string
        #desc: const char*
        #fields_map: map~string, field_acc~*
        +getDesc() const char*
    }

    class GGDTDevice {
        -event_time: int
        -counter: int
        -cabin_num: uint
        -status: uint
    }

    class TDDJDevice {
        -channel: uint
        -sample_time: uint
        -data_buffer: cyclic_vector~double~
    }

    class JITODevice {
        -timestamp: int
        -total_utilization: int
        -charge_level: double
        -status: uint
    }

    SunhuaGate "1" *-- "*" Device : manages
    Device <|-- GGDTDevice
    Device <|-- TDDJDevice
    Device <|-- JITODevice
```

### Key Architectural Components

1. **Thread-Safe Singleton Pattern (`SunhuaGate::getInstance`)**:
   Uses GCC `__cxa_guard_acquire` / `__cxa_guard_release` primitives to construct a static instance of `SunhuaGate` holding a global device map (`std::map<std::string, Device*>`).

2. **Polymorphic Device Class Hierarchy**:
   Inherits from abstract base class `Device`. Each subclass encapsulates specific hardware state and registers a static `field_acc_map` containing metadata and function callbacks for each observable property.

3. **Field Accessor Reflection Table (`field_acc<T>`)**:
   For every device parameter, the binary constructs a `field_acc` table consisting of three function pointers (C++ lambdas):
   - `stream_reader`: `char* (*)(Device* self, char* stream_ptr, char* stream_end)` — Parses and validates incoming batch updates from standard input streams.
   - `string_formatter`: `void (*)(std::string* out, Device* self)` — Formats the parameter value into human-readable text for terminal display.
   - `interactive_setter`: `void (*)(Device* self)` — Handles interactive CLI configuration updates.

4. **Custom Cyclic Vector (`cyclic_vector<T>`)**:
   A custom ring-buffer container wrapping `std::vector<T>`. It tracks `capacity`, `index`, and automatically wraps element pointers (`index % capacity`), ensuring bounded buffer overwrites for continuous telemetry sampling.

---

## 3. Serial Number (SN) Validation Engine (`isValidSN`)

All operations requiring device identification pass through `SunhuaGate::isValidSN`. The binary enforces a strict 14-character alphanumeric Serial Number format.

### Serial Number Format Specification

$$\text{SN} = \underbrace{\text{"SHC"}}_{\text{Prefix (3 chars)}} + \underbrace{\text{TYPE}}_{\text{4 chars}} + \underbrace{\text{HEX ID}}_{\text{7 chars}}$$

- **Offset 0..2 (3 chars)**: Must match literal string `"SHC"` (`'S'`, `'H'`, `'C'`).
- **Offset 3..6 (4 chars)**: Must match one of three valid 32-bit device identifiers (checked in little-endian order):
  - `0x4a444454` $\rightarrow$ `"TDDJ"`
  - `0x4f54494a` $\rightarrow$ `"JITO"`
  - `0x54444747` $\rightarrow$ `"GGDT"`
- **Character Set Constraint**: Every character in the 14-byte string must satisfy `isupper(c)` or `isdigit(c)`.
- **Offset 7..13 (7 chars)**: Must be a valid 7-digit hex string. `__isoc23_strtoull(c_str + 7, &endptr, 16)` is called, and `endptr` **must equal `c_str + 14`**.

### Decompiled Validation Logic

```cpp
bool SunhuaGate::isValidSN(const std::string& sn_str, SN* out_sn) const {
    if (sn_str.size() != 14) return false;
    if (sn_str[0] != 'S' || sn_str[1] != 'H' || sn_str[2] != 'C') return false;

    uint32_t type_code = *reinterpret_cast<const uint32_t*>(sn_str.c_str() + 3);
    if (type_code != 0x4a444454 && type_code != 0x4f54494a && type_code != 0x54444747) {
        return false;
    }

    for (char c : sn_str) {
        if (!isupper(c) && !isdigit(c)) return false;
    }

    char* endptr = nullptr;
    unsigned long long hex_val = __isoc23_strtoull(sn_str.c_str() + 7, &endptr, 16);
    if (endptr != sn_str.c_str() + 14) return false;

    if (out_sn != nullptr) {
        out_sn->type = type_code;
        out_sn->id = hex_val;
    }
    return true;
}
```

---

## 4. Subsystem & Device Specifications

According to firmware documentation (`SunHua_Gate.pdf`), the gateway manages three specialized IoT devices:

```
+-------------------------------------------------------------------------+
|                              SunHua Gate                                |
+-----------------------------------+-------------------------------------+
                                    |
     +------------------------------+------------------------------+
     |                              |                              |
+----+----+                    +----+----+                    +----+----+
|  GGDT   |                    |  TDDJ   |                    |  JITO   |
| (Toilet |                    | (Toxicity|                    | (Robot  |
| Monitor)|                    | Detector)|                    | Coworker|
+---------+                    +---------+                    +---------+
```

### 1. GGDT Device (Guan Gan Duan Shi — Toilet Short Video Monitor)
- **Description**: Monitors employee productivity and detects short video consumption during break room/toilet visits.
- **Heap Allocation Size**: `0x48` bytes (`operator new(0x48)`).
- **Parameters**:
  - `ts` (Event Time): Integer Unix timestamp. Formatted via `localtime_r` + `strftime("%H:%M:%S %d.%m.%Y")`.
  - `ct` (Counter): Integer event counter. **Enforces strict increment constraint**: input counter value MUST equal `current_counter + 1`.
  - `tcid` (Toilet Cabin Num): Integer cabin ID (`0 <= tcid < 8`).
  - `st` (Status): Status state (`0` = `INACTIVE`, `1` = `ARMED`, `2` = `YOUTUBE SHORTS WATCHED`).

### 2. TDDJ Device (Tong Shi De Du Ji — Coworker Toxicity Detector)
- **Description**: Analyzes workplace conversation intensity, interaction frequency, and toxicity sentiment.
- **Heap Allocation Size**: `0x60` bytes (`operator new(0x60)`).
- **Parameters**:
  - `ch` (Channel): Integer audio channel ID (`0 <= ch <= 32`).
  - `st` (Sample Time / Status): Integer sample timer (`0 <= st <= 16384`).
  - `dat` (Data Stream): Telemetry payload stored inside a `cyclic_vector<double>` (default capacity 16).
  - *Special Mechanism*: Interactive editing allows resizing the ring buffer capacity up to 16,384 (`0x4000`) elements via `cyclic_vector::resize`.

### 3. JITO Device (Ji Qi Ren Tong Shi — Robot Coworker)
- **Description**: Autonomous robotic colleague tracking system for 24/7 task execution telemetry.
- **Heap Allocation Size**: `0x58` bytes (`operator new(0x58)`).
- **Parameters**:
  - `ts` (Timestamp): Integer Unix timestamp.
  - `tu` (Total Utilization): Total work utilization score. Enforces `new_tu - old_tu <= 5000`.
  - `chg` (Charge Level): Battery percentage (`0.0 <= chg <= 100.0`, warns if `< 20.0`).
  - `st` (Status): Operational status code (`0 <= st <= 3`).

---

## 5. Batch Parameter Stream Update Protocol (`readParamsStream`)

Option `[6]` in the CLI menu triggers `readParamsStream()`, allowing high-speed batch stream synchronization over CLI / TCP 6767.

### Stream Protocol Format Grammar

```
StreamPayload ::= SerialHeader PayloadBody 'q'
SerialHeader  ::= Length ':' SerialNumber 'd'
Length        ::= [0-9]+
PayloadBody   ::= (FieldEntry)*
FieldEntry    ::= Length ':' FieldName DataItem
DataItem      ::= IntData | FloatData | ListData
IntData       ::= 'i' Value 'q'
FloatData     ::= 'f' Value 'q'
ListData      ::= 'l' (DataItem)* 'q'
```

### Parsing Algorithm Workflow

1. Reads up to 1024 bytes (`0x400`) into a stack buffer.
2. `parse_string`: Reads `<length>:<SN>` to extract serial number.
3. `isValidSN`: Validates format and checks if device exists in `SunhuaGate::devices` map.
4. Verifies presence of command marker `'d'`.
5. Enters update loop:
   - Reads field name via `parse_string`.
   - Looks up field name in the target device's `fields_map`.
   - Dispatches to the field's `stream_reader` lambda, which parses typed data (`parse_int`, `parse_float`, `parse_int_list`, or `parse_float_list`).
   - Terminates when character `'q'` is encountered. Output: `"OK"`.

### Example Stream Payload

```text
14:SHCGGDT0000001d2:tsi1700000000q2:cti1q4:tcidi3q2:sti2q
```
- **Device SN**: `SHCGGDT0000001`
- **Fields Updated**:
  - `ts` $\rightarrow$ `1700000000`
  - `ct` $\rightarrow$ `1` (incremented from initial 0)
  - `tcid` $\rightarrow$ `3`
  - `st` $\rightarrow$ `2` (`YOUTUBE SHORTS WATCHED`)

---

## 6. Verification & Artifacts

All static decompilation findings were verified dynamically.

- **Target Note**: `RE-Targets/sunhuagate/_TARGET_NOTE.md`
- **Solve Log**: `RE-Targets/sunhuagate/_SOLVE_LOG.md`
- **Approach Plan**: `RE-Targets/sunhuagate/approaches/approach_01_static_and_dynamic_analysis.md`
- **Pwn / Automation Harness**: `RE-Targets/sunhuagate/artifacts/test_sunhuagate.py`
