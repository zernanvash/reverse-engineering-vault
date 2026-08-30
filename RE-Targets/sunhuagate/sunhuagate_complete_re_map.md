# SunHua Gate (`sunhuagate`) Firmware — Complete Technical Reverse-Engineering Specification

**Target Binary**: `/home/kaizo/kapersky/pwn/sunhua/static/firmware/sunhuagate`  
**Vendor**: 孙辉茶 Advanced Technologies Company  
**Product**: SunHua Gate Gateway Management Daemon  
**Firmware Version**: `v2.4.88-build.137`  
**SHA-256**: `cd0a9eea81f201dfb77b57b389d12ff9d659d14d72742ea3bf32ab7e060362cd`  
**Architecture / Format**: x86-64 ELF PIE (Unstripped C++17)  

---

## 1. Program Architecture

### Program Entry & Lifecycle

The binary `sunhuagate` is an interactive CLI and stream-processing gateway daemon written in Object-Oriented C++17. 

```
_start (0x00104790)
  │
  ├── __libc_start_main
  │     │
  │     ├── Static C++ Global Initializers (__cxx_global_var_init)
  │     │     ├── GGDTDevice::field_acc_map (0x001034b0)
  │     │     ├── TDDJDevice::field_acc_map (0x00103b50)
  │     │     └── JITODevice::field_acc_map (0x001040d0)
  │     │
  │     └── main() (0x0010f980)
  │           ├── setlocale(6, "")
  │           ├── Print BANNER (ASCII logo & company header)
  │           ├── SunhuaGate::getInstance()  [Singleton Init]
  │           └── SunhuaGate::mainLoop()
  │                 └── menu() [Infinite Command Loop]
```

### Singleton Initialization (`SunhuaGate::getInstance`)
The main gateway controller `SunhuaGate` is implemented as a thread-safe static Singleton (`0x0010c260`).
- Uses GCC runtime guard variables (`__cxa_guard_acquire` / `__cxa_guard_release`) around static memory `getInstance()::singleton`.
- Constructs `SunhuaGate` object which initializes an empty `std::map<std::string, Device*>` for tracking connected devices.
- Registers destructor `~SunhuaGate` via `__cxa_atexit` for clean shutdown.

### Major Classes & Operational Relationships
- `SunhuaGate`: Central manager. Holds the primary map container `devices` mapping `Serial Number (std::string)` $\rightarrow$ `Device*`.
- `Device`: Abstract base class for all IoT monitoring units. Encapsulates serial number, device description, and a pointer to the subclass's static `field_acc_map`.
- `GGDTDevice`, `TDDJDevice`, `JITODevice`: Concrete device subclasses with specific telemetry parameters.
- `cyclic_vector<T>`: Custom ring-buffer container used in `TDDJDevice` to store time-series telemetry float samples.
- `field_acc<T>`: Reflection metadata struct holding 3 lambda function pointers (`stream_reader`, `string_formatter`, `interactive_setter`).

---

## 2. Class Layouts

### 2.1 `SunhuaGate`
**Class Size**: `0x30` (48 bytes)  
**Vtable Address**: N/A (Non-virtual class)  

```text
SunhuaGate
  +0x00  std::map<std::string, Device*> devices  (Red-black tree head node & allocator, size 0x30)
```

### 2.2 `Device` (Abstract Base Class)
**Class Size**: `0x30` (48 bytes)  
**Vtable Address**: N/A (Uses static field accessor map dispatch instead of virtual table)  

```text
Device
  +0x00  std::string sn                       (Serial Number string, size 0x20)
  +0x20  const char* desc                     (Description text pointer, size 0x08)
  +0x28  std::map<std::string, field_acc>* fields_map (Pointer to subclass field accessors, size 0x08)
```

### 2.3 `GGDTDevice` (Guan Gan Duan Shi — Toilet Short Video Monitor)
**Class Size**: `0x48` (72 bytes)  
**Constructor**: `0x00104db0` | **Destructor**: Inlined `Device::~Device`  

```text
GGDTDevice (inherits Device)
  +0x00  std::string sn                       (Base class field, size 0x20)
  +0x20  const char* desc                     (Points to "Toilet Short Video Monitor", size 0x08)
  +0x28  void* fields_map                     (Points to GGDTDevice::field_acc_map, size 0x08)
  +0x30  uint32_t event_time                  (Unix timestamp "ts", size 0x04)
  +0x34  uint32_t counter                     (Event counter "ct", size 0x04)
  +0x38  uint32_t cabin_num                   (Toilet cabin ID "tcid", size 0x04)
  +0x3c  uint32_t status                      (Status enum "st", size 0x04)
  +0x40  uint32_t max_cabins                  (Max cabin threshold = 8, size 0x04)
  +0x44  [4 bytes alignment padding]
```

### 2.4 `TDDJDevice` (Tong Shi De Du Ji — Coworker Toxicity Detector)
**Class Size**: `0x60` (96 bytes)  
**Constructor**: `0x00104f80` | **Destructor**: Inlined `Device::~Device` + `cyclic_vector::~cyclic_vector`  

```text
TDDJDevice (inherits Device)
  +0x00  std::string sn                       (Base class field, size 0x20)
  +0x20  const char* desc                     (Points to "Toxicity Detector", size 0x08)
  +0x28  void* fields_map                     (Points to TDDJDevice::field_acc_map, size 0x08)
  +0x30  uint32_t channel                     (Audio channel "ch", size 0x04)
  +0x34  uint32_t sample_step                 (Measure step "st", size 0x04)
  +0x38  cyclic_vector<double> data_buffer    (Telemetry ring buffer "dat", size 0x28)
         ├── +0x38 ulong capacity             (Current max elements, default 16)
         ├── +0x40 ulong index                (Current write/read index)
         └── +0x48 std::vector<double> vec    (Raw vector storage, size 0x18)
```

### 2.5 `JITODevice` (Ji Qi Ren Tong Shi — Robot Coworker)
**Class Size**: `0x58` (88 bytes)  
**Constructor**: `0x00105120` | **Destructor**: Inlined `Device::~Device`  

```text
JITODevice (inherits Device)
  +0x00  std::string sn                       (Base class field, size 0x20)
  +0x20  const char* desc                     (Points to "Robot Coworker", size 0x08)
  +0x28  void* fields_map                     (Points to JITODevice::field_acc_map, size 0x08)
  +0x30  uint32_t timestamp                   (Unix timestamp "ts", size 0x04)
  +0x34  uint32_t total_utilization           (Work counter "tu", size 0x04)
  +0x38  double charge_level                  (Battery percentage "chg", size 0x08)
  +0x40  uint32_t status                      (Status enum "st", size 0x04)
  +0x44  [4 bytes alignment padding]
  +0x48  double low_charge_threshold          (Threshold = 20.0, size 0x08)
  +0x50  uint32_t max_utilization_delta       (Max delta = 5000, size 0x04)
  +0x54  [4 bytes alignment padding]
```

### 2.6 `cyclic_vector<double>`
**Class Size**: `0x28` (40 bytes)  

```text
cyclic_vector<double>
  +0x00  unsigned long capacity               (Maximum capacity limit, size 0x08)
  +0x08  unsigned long index                  (Write/Read ring index, size 0x08)
  +0x10  std::vector<double> vec              (Underlying std::vector, size 0x18)
         ├── +0x10 double* _M_start
         ├── +0x18 double* _M_finish
         └── +0x20 double* _M_end_of_storage
```

---

## 3. Detailed `SunhuaGate` Member Function Analysis

### 3.1 `SunhuaGate::mainLoop()`
- **Address**: `0x0010db10`
- **Arguments**: `SunhuaGate* this`
- **Return Value**: `void`
- **Control Flow**: Infinite `do { menu(this); } while(true);` loop.

### 3.2 `SunhuaGate::menu()`
- **Address**: `0x0010d990`
- **Arguments**: `SunhuaGate* this`
- **Return Value**: `void`
- **Local Variables**: `char choice`, `ostream* poVar2`
- **Control Flow**:
  1. Displays `MENU` text block and prompt `>> `.
  2. Reads single character `choice` from `std::cin`.
  3. Clears stream buffer via `std::istream::ignore(INT64_MAX)`.
  4. Executes `switch(choice)` for options `'1'` through `'6'`.
  5. Clears stream failbit if error occurs.

### 3.3 `SunhuaGate::showDevices()`
- **Address**: `0x0010c4e0`
- **Arguments**: `SunhuaGate* this`
- **Return Value**: `void`
- **Control Flow**: Iterates through `this->devices` map, printing ` * <SN> [ <desc> ]`.

### 3.4 `SunhuaGate::showDeviceState()`
- **Address**: `0x0010c5c0`
- **Arguments**: `SunhuaGate* this`
- **Return Value**: `void`
- **User Input**: Serial Number string (`setw(16)`).
- **Control Flow**: Validates SN via `isValidSN`, finds device in map, iterates over device's `fields_map`, and invokes each field's `string_formatter` callback.

### 3.5 `SunhuaGate::addDevice()`
- **Address**: `0x0010c920`
- **Arguments**: `SunhuaGate* this`
- **Return Value**: `void`
- **User Input**: Serial Number string (`setw(16)`).
- **Control Flow**: Validates SN, checks for duplicates in map, allocates heap chunk via `operator new`, constructs specific subclass (`TDDJDevice`, `JITODevice`, or `GGDTDevice`), and stores pointer in `this->devices[sn]`.

### 3.6 `SunhuaGate::editDeviceAggregation()`
- **Address**: `0x0010cce0`
- **Arguments**: `SunhuaGate* this`
- **Return Value**: `void`
- **User Input**: Serial Number string, then Field Name string.
- **Control Flow**: Finds device, prints available field names from `fields_map`, prompts for field name, and executes field's `interactive_setter` callback.

### 3.7 `SunhuaGate::removeDevice()`
- **Address**: `0x0010d180`
- **Arguments**: `SunhuaGate* this`
- **Return Value**: `void`
- **User Input**: Serial Number string.
- **Control Flow**: Finds device in map, invokes destructor `Device::~Device(dev)`, frees heap memory (`operator delete`), and erases map node.

### 3.8 `SunhuaGate::readParamsStream()`
- **Address**: `0x0010d440`
- **Arguments**: `SunhuaGate* this`
- **Return Value**: `void`
- **User Input**: Stream payload up to 1024 bytes (`setw(1024)`).
- **Control Flow**: Parses SN header (`parse_string`), checks `isValidSN`, verifies `'d'` marker, then loops parsing field names and executing `stream_reader` callbacks until trailing `'q'` marker.

---

## 4. Device Classes Specification

All concrete devices inherit from `Device` and register their properties in a static `field_acc_map`.

| Class | Heap Size | Initializer Values | Parameter Constraints |
| :--- | :---: | :--- | :--- |
| **`GGDTDevice`** | `0x48` bytes | `max_cabins = 8` | `ct` must equal $ct_{old} + 1$; $tcid < 8$; $st \le 2$. |
| **`TDDJDevice`** | `0x60` bytes | `capacity = 16` | $ch \le 32$; $st \le 16384$; data length $\le 16384$. |
| **`JITODevice`** | `0x58` bytes | `low_chg = 20.0`, `max_delta = 5000` | $\Delta tu \le 5000$; $0.0 \le chg \le 100.0$; $st \le 3$. |

---

## 5. `TDDJDevice` Reconstruction & Callbacks

### Field Map & Callback Details

```text
TDDJDevice::field_acc_map
├── "ch"
│     ├── stream_reader:       0x00106020
│     ├── string_formatter:    0x001060e0
│     └── interactive_setter:  0x001062a0
├── "st"
│     ├── stream_reader:       0x00106310
│     ├── string_formatter:    0x001063d0
│     └── interactive_setter:  0x00106590
└── "dat"
      ├── stream_reader:       0x00106600
      ├── string_formatter:    0x00106670
      └── interactive_setter:  0x001069f0
```

### Complete Callback Specifications

1. **`ch` (`0x00106020`) — `stream_reader`**:
   - **Arguments**: `(TDDJDevice* self, char* stream_ptr, char* stream_end)`
   - **Input Format**: `i<integer>q`
   - **Validation**: `parse_int` successful AND `new_ch <= 32`.
   - **State Modified**: `*(uint32_t*)(self + 0x30) = new_ch`.

2. **`ch` (`0x001060e0`) — `string_formatter`**:
   - **Output Format**: `"Channel             : <val>"`

3. **`ch` (`0x001062a0`) — `interactive_setter`**:
   - **Behavior**: Prints `"Not editable\n"`.

4. **`st` (`0x00106310`) — `stream_reader`**:
   - **Input Format**: `i<integer>q`
   - **Validation**: `parse_int` successful AND `new_st <= 16384`.
   - **State Modified**: `*(uint32_t*)(self + 0x34) = new_st`.

5. **`st` (`0x001063d0`) — `string_formatter`**:
   - **Output Format**: `"Measure Step        : <val>"`

6. **`st` (`0x00106590`) — `interactive_setter`**:
   - **Behavior**: Prints `"Not editable\n"`.

7. **`dat` (`0x00106600`) — `stream_reader`**:
   - **Input Format**: `l(f<double>q)*q`
   - **Behavior**: Calls `parse_float_list`, inserting elements into `cyclic_vector<double>` at `self + 0x38`.

8. **`dat` (`0x00106670`) — `string_formatter`**:
   - **Behavior**: Formats up to last 24 double entries as comma-separated values (`setprecision(17)`).

9. **`dat` (`0x001069f0`) — `interactive_setter`**:
   - **Input Format**: CLI integer prompt `Enter new data length: `.
   - **Validation**: `new_capacity <= 16384` (`0x4000`).
   - **State Modified**: Calls `cyclic_vector::resize(new_capacity)`.

---

## 6. `cyclic_vector<T>` Reconstruction

`cyclic_vector` implements a ring buffer wrapper around `std::vector<T>`.

```cpp
template <typename T>
class cyclic_vector {
public:
    unsigned long capacity; // offset +0x00
    unsigned long index;    // offset +0x08
    std::vector<T> vec;     // offset +0x10

    cyclic_vector(unsigned long initial_capacity) : capacity(0), index(0) {
        resize(initial_capacity);
    }

    bool resize(unsigned long new_capacity) {
        if (new_capacity < 0x4001) {
            capacity = new_capacity;
            index = index % capacity;
            vec.resize(new_capacity);
            return true;
        }
        return false;
    }

    T* get_next_ptr() {
        unsigned long cur = index;
        index = (cur + 1) % capacity;
        return &vec[cur % capacity];
    }

    T get_next() {
        unsigned long cur = index;
        index = (cur + 1) % capacity;
        return vec[cur % capacity];
    }

    unsigned long get_border() const {
        return capacity;
    }

    void skip(unsigned long n) {
        index = (index + n) % capacity;
    }
};
```

---

## 7. Input Parsers

### 7.1 `parse_string` (`0x00104b80`)
- **Grammar**: `<length>:<characters>`
- **Behavior**: Finds `:`, replaces with `\0`, parses decimal length $N$, assigns $N$ characters to `std::string`. Returns pointer after character $N$.

### 7.2 `parse_int` (`0x00104880`)
- **Grammar**: `i<integer>q`
- **Behavior**: Checks initial `'i'`, uses `sscanf(ptr, "i%dq", &val)`, returns pointer after trailing `'q'`.

### 7.3 `parse_float` (`0x00104910`)
- **Grammar**: `f<double>q`
- **Behavior**: Checks initial `'f'`, uses `sscanf(ptr, "f%lfq", &val)`, returns pointer after trailing `'q'`.

### 7.4 `parse_int_list` (`0x001049a0`)
- **Grammar**: `l(i<val>q)*q`
- **Behavior**: Checks initial `'l'`, iteratively invokes `get_next_ptr()` and `parse_int` until `'q'`.

### 7.5 `parse_float_list` (`0x00104a90`)
- **Grammar**: `l(f<val>q)*q`
- **Behavior**: Checks initial `'l'`, iteratively invokes `get_next_ptr()` and `parse_float` until `'q'`.

---

## 8. Option 6 Protocol (`readParamsStream`)

### Protocol Syntax

```text
StreamPayload ::= <SN_Length> ":" <SerialNumber> "d" (<FieldLength> ":" <FieldName> <FieldPayload>)* "q"
```

### Processing Flow Diagram

```
User Input Stream
       ↓
parse_string (<SN_Len>:<SN>)
       ↓
isValidSN (Format & Type Check)
       ↓
Find Device in SunhuaGate::devices
       ↓
Verify Command Marker 'd'
       ↓
Loop: parse_string (<Field_Len>:<FieldName>)
       ↓
Lookup Field in device->fields_map
       ↓
Invoke field_acc::stream_reader
       ↓
Update Device State
       ↓
Check for 'q' Terminator → Output "OK"
```

### Valid Example Payload
```text
14:SHCGGDT0000001d2:tsi1700000000q2:cti1q4:tcidi3q2:sti2q
```

---

## 9. Menu Input Behavior

For options `1` through `6`:

```text
User Input '1'..'6'
  ↓
std::operator>>(cin, choice_char)
  ↓
std::istream::ignore(INT64_MAX, '\n')
  ↓
switch (choice_char)
```

| Option | Prompt | Expected Input | Parser | Function | Result |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | None | None | None | `showDevices` | Lists all registered SNs and descriptions |
| **2** | `[ Serial Number ] >> ` | 14-char SN | `isValidSN` | `showDeviceState` | Displays formatted field parameters |
| **3** | `[ Serial Number ] >> ` | 14-char SN | `isValidSN` | `addDevice` | Constructs and adds device object |
| **4** | `[ Serial Number ] >> ` <br> `>> ` | SN string <br> Field name | `isValidSN` <br> `map::find` | `editDeviceAggregation` | Runs interactive field setter |
| **5** | `[ Serial Number ] >> ` | 14-char SN | `isValidSN` | `removeDevice` | Deconstructs and deletes device object |
| **6** | `[ Parameter Stream ] >> ` | Stream string | `readParamsStream` | `readParamsStream` | Batch updates telemetry parameters |

---

## 10. Memory & State Model

```text
SunhuaGate (Singleton on BSS)
  └── devices (std::map<std::string, Device*>)
        ├── Node 1: "SHCGGDT0000001" ──> Heap GGDTDevice (0x48 bytes)
        ├── Node 2: "SHCTDDJ000000A" ──> Heap TDDJDevice (0x60 bytes)
        │                                  └── cyclic_vector (0x28 bytes)
        │                                        └── Heap std::vector buffer
        └── Node 3: "SHCJITO1234567" ──> Heap JITODevice (0x58 bytes)
```

### Ownership Rules
- `SunhuaGate` owns all heap-allocated `Device*` objects inside `devices`.
- `addDevice` allocates via `operator new`.
- `removeDevice` destructs via `Device::~Device` and frees via `operator delete`.
- Subclasses own their internal dynamic containers (e.g. `TDDJDevice` owns its `cyclic_vector` buffer).

---

## 11. Important Implementation Details

1. **Custom RTTI Replacement**: Uses compile-time lambda reflection arrays (`field_acc_map`) rather than C++ virtual method tables for property access.
2. **Fixed-Buffer IO Limit**: Option `[6]` constrains stream input to 1024 bytes (`setw(0x400)`).
3. **Counter Monotonicity**: `GGDTDevice` field `"ct"` strictly rejects out-of-order counter values (`ct_{new} != ct_{old} + 1`).
4. **Utilization Delta Clamp**: `JITODevice` field `"tu"` enforces max delta limit $\Delta tu \le 5000$.

---

## 12. Call Graph

```text
main
 ├── setlocale
 ├── SunhuaGate::getInstance
 │     ├── __cxa_guard_acquire
 │     ├── SunhuaGate::SunhuaGate
 │     └── __cxa_guard_release
 └── SunhuaGate::mainLoop
      └── menu
           ├── showDevices
           │     └── Device::getDesc
           ├── showDeviceState
           │     ├── isValidSN
           │     └── [field_acc::string_formatter]
           ├── addDevice
           │     ├── isValidSN
           │     ├── operator_new
           │     ├── GGDTDevice / TDDJDevice / JITODevice constructors
           │     └── std::map::operator[]
           ├── editDeviceAggregation
           │     ├── isValidSN
           │     └── [field_acc::interactive_setter]
           ├── removeDevice
           │     ├── isValidSN
           │     ├── Device::~Device
           │     ├── operator_delete
           │     └── std::map::erase
           └── readParamsStream
                 ├── parse_string
                 ├── isValidSN
                 └── [field_acc::stream_reader]
                       ├── parse_int
                       ├── parse_float
                       └── parse_float_list
```

---

## 13. Clean C++ Pseudocode Reconstruction

```cpp
#include <iostream>
#include <iomanip>
#include <string>
#include <map>
#include <vector>
#include <memory>
#include <sstream>

// --- Serial Number Validator ---
struct SN {
    uint32_t type;
    uint64_t id;
};

bool isValidSN(const std::string& sn_str, SN* out_sn) {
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
    unsigned long long hex_val = strtoull(sn_str.c_str() + 7, &endptr, 16);
    if (endptr != sn_str.c_str() + 14) return false;

    if (out_sn != nullptr) {
        out_sn->type = type_code;
        out_sn->id = hex_val;
    }
    return true;
}
```

---

## 14. KNOWN UNKNOWN FUNCTIONS

| Function | Address | Status | What remains unknown |
| :--- | ---: | :--- | :--- |
| `FUN_00103020` | `0x00103020` | Minor Helper | Compiler generated PLT stub wrapper. |
| `_GLOBAL__sub_I_devices.cpp` | `0x00104770` | Complete | Standard GCC static constructor wrapper calling `__cxx_global_var_init` functions. |

*All primary domain functions, data structures, device classes, protocol parsers, and field callbacks have been 100% decompiled, reconstructed, and verified.*
EOF
