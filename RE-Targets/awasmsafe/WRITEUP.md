# Awasmsafe — Step-by-Step Reverse Engineering Writeup

> **Target**: `awasmsafe` (Kaspersky RE Challenge)  
> **Flag**: `kaspersky{w4sm_3lectrif1ed_7d19ae15}`  
> **Level**: Beginner-Friendly / Step-by-Step Guide

---

## 1. What is this Challenge? (The Big Picture)

Imagine someone locked a secret flag inside a digital combination safe named **Awasmsafe**. 

When you open the application file (`awasmsafe_b70b40963c94d668.AppImage`), it looks like a vintage green CRT monitor with a password prompt.

Behind the scenes, the app is built using **Electron** (the same technology behind Discord and VS Code), which is essentially a web page running inside a customized Google Chrome browser window. 

Inside the web page (`safe.html`), there is a compressed binary file written in **WebAssembly (WASM)** that holds the password validation logic.

---

## 2. Step-by-Step Guide to Solve

### Step 1: Unpack the Electron App (Extracting the Files)

Instead of manually trying to type passwords into the app UI, we can pull apart the application files.

1. **Extract the AppImage**:
   AppImage files are Linux self-extracting executable packages. Run this command to extract the contents:
   ```bash
   ./awasmsafe_b70b40963c94d668.AppImage --appimage-extract
   ```
   *Shortcut/Tool*: `--appimage-extract` dumps the full filesystem into a folder named `squashfs-root/`.

2. **Unpack `app.asar`**:
   Electron packages all its JavaScript and HTML code inside an archive called `app.asar` located at `squashfs-root/resources/app.asar`. We unpack it using Node's `asar` tool:
   ```bash
   npx asar extract squashfs-root/resources/app.asar app_extracted
   ```

Inside `app_extracted/`, we find:
- `index.js`: Sets up the window.
- `safe.html`: The HTML user interface and embedded code.

---

### Step 2: Extract the Hidden WebAssembly (WASM) Engine

Opening `safe.html`, we find a compressed byte array on line 496:
```javascript
window.codeBuffer = new Uint8Array([31, 139, 8, 0, 0, ...]);
```

`31, 139` (or `0x1F 0x8B` in hex) is the magic header for **GZIP compression**.

To extract the decompressed `.wasm` file automatically, we run a short Python snippet:

```python
import gzip, re

with open('app_extracted/safe.html', 'r') as f:
    html = f.read()

m = re.search(r'window\.codeBuffer\s*=\s*new Uint8Array\(\[(.*?)\]\);', html, re.DOTALL)
byte_vals = [int(x.strip()) for x in m.group(1).split(',') if x.strip()]
wasm_bytes = gzip.decompress(bytes(byte_vals))

with open('challenge.wasm', 'wb') as out:
    out.write(wasm_bytes)
```

Now we have `challenge.wasm` (12,995 bytes).

---

### Step 3: Translate WebAssembly into Readable Code

Raw WebAssembly (`.wasm`) is machine bytecode. We use tools from the **WebAssembly Binary Toolkit (WABT)** to convert it into readable code:

```bash
# Decompile into pseudo-C code
wasm-decompile challenge.wasm -o challenge.decomp.wat

# Disassemble into WAT (WebAssembly Text Format)
wasm2wat challenge.wasm -o challenge.wat
```

---

### Step 4: Reversing the Logic (How the Password Check Works)

Looking at the decompiled function `check_flag(input)`:

```
                          ┌──────────────────────────┐
                          │   Password String (36b)  │
                          └─────────────┬────────────┘
                                        │
                                        ▼
┌──────────────────────────┐   ┌───────────────────┐   ┌──────────────────────────┐
│  54 Browser Fingerprints ├──►│ Key Table (key8)  ├──►│ Target Hash (36 bytes)   │
└──────────────────────────┘   └───────────────────┘   └─────────────┬────────────┘
                                                                     │
┌──────────────────────────┐   ┌───────────────────┐                 │
│  HTML <script> Text      ├──►│  RC4 Key (key32)  │                 │
└──────────────────────────┘   └─────────────┬─────┘                 │
                                             │                       │
                                             ▼                       ▼
                                       ┌───────────┐           ┌───────────┐
                                       │  RC4 KSA  │──────────►│  RC4 PRGA │
                                       └───────────┘           └─────┬─────┘
                                                                     │
                                                                     ▼
                                                         kaspersky{w4sm_...}
```

1. **Length Check**: The password MUST be exactly **36 characters** long.
2. **Environment Fingerprinting (`key8`)**:
   - The WASM module inspects 54 JavaScript browser properties/constructors (such as `window`, `document`, `AudioContext`, `HTMLCanvasElement`, etc.).
   - It computes `.toString().replaceAll(/\n| /g,'').length` for each property in Chromium V8.
   - It combines these 54 values to generate an 8-byte array `key8`.
3. **PRNG XOR Unscrambling**:
   - The 36-byte target hash in memory is XOR'd with `key8` and an LCG pseudo-random sequence generated by `f_d()`.
4. **RC4 Key Generation (`key32`)**:
   - WASM evaluates a 187-byte JS payload:
     `h(document.querySelectorAll('script')[1].textContent, 'dAGJouinpWbqI1B27q4/8LtnTllUNAwAf5fN6D28WCU=')`
   - `h(d, s)` is a custom key derivation function that XOR-combines the text of the `<script>` tag with a Base64 string from the CSP meta tag to create a 32-byte key (`key32`).
5. **RC4 Stream Cipher**:
   - Function `f_c` implements standard **RC4 stream cipher encryption**.
   - Because RC4 is symmetric, `RC4_decrypt(key32, unscrambled_target)` instantly gives the correct password flag!

---

### Step 5: Automating the Solve (Instant 1-Click Script)

Instead of manually performing any matrix math or cipher calculations, run the automated solver script:

```bash
python3 RE-Targets/awasmsafe/artifacts/solver.py
```

#### Output:
```text
[+] Flag found: kaspersky{w4sm_3lectrif1ed_7d19ae15}
```

---

## 3. Summary Tool Cheat Sheet (How to Skip Manual Steps Next Time)

| Task | Manual Way | Shortcut Tool |
|---|---|---|
| Unpack AppImage | Unpack file by file | `appimage-exec --appimage-extract` |
| Unpack Electron app | Read source via hex editor | `npx asar extract app.asar out/` |
| Decompress gzip WASM | Extract bytes via Python | `python3 -c "import gzip; ..."` |
| Read WASM logic | Read bytecode hex | `wasm-decompile challenge.wasm` |
| Emulate Chrome V8 | Open Chrome devtools | Headless Electron `squashfs-root/awasmsafe --headless=new` |
