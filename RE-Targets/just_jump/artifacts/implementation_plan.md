# Implementation Plan — Solving `just_jump` (ThryveCTF 2026)

---

## 1. Target Summary & Architecture Blueprint

```mermaid
graph TD
    Launcher[Game.exe] -->|Loads| Engine[UnityPlayer.dll]
    Engine -->|Initializes Mono Runtime| Mono[MonoBleedingEdge]
    Mono -->|Executes CIL Bytecode| GameLogic[Assembly-CSharp.dll]
    GameLogic --> Player[PlayerController]
    GameLogic --> Coins[ServerCoin x10]
    GameLogic --> Sign[SignInteraction / FlagSign]
    GameLogic --> API[ChallengeAPI]
    Scene[level1 Asset] -->|Spawns Objects| GameLogic
```

### Key Components Identified:
- **`PlayerController`** (`0x249c`–`0x2700`): Physics controller governing horizontal velocity (`moveSpeed = 5.0f`), jump force (`jumpForce = 12.0f`), grounded checks (`isGrounded`), and fall boundary reset (`deathY = -10.0f`).
- **`ServerCoin`** (`0x279b`–`0x2858`): 10 coin instances placed across platforms in `level1` with `coinId` $1 \dots 10$. Touching a coin sends `CollectCoin(coinId)` to `ChallengeAPI`.
- **`SignInteraction`** (`0x2aa0`–`0x2e54`): Interacting with `FlagSign` checks `CollectedCoins >= 10` before calling `ChallengeAPI.Instance.RequestFlag()`.
- **`ChallengeAPI`** (`0x216c`–`0x22ac`): Manages the 3-step REST state machine (`/api/session/start`, `/api/coin/collect`, `/api/finish`).

---

## 2. Implementation Tracks

```mermaid
flowchart LR
    A[Choose Solution Track] --> B[Track 1: Automated IL Patching]
    A --> C[Track 2: Dynamic x64dbg / dnSpy Debugging]
    A --> D[Track 3: Local Server Simulation]
    B --> E[Run Patched Game & Trigger Flag]
    C --> E
    D --> E
```

### Track 1: Automated Binary & IL Patching (Recommended)

Directly patch the CIL instructions in [`Assembly-CSharp.dll`](file:///home/kaizo/thryvectf/rev/just_jump/Just_Jump/My project_Data/Managed/Assembly-CSharp.dll) to grant the player infinite flight and disable death triggers.

#### Plan of Action:
1. **Backup Original Assembly**:
   Copy `Assembly-CSharp.dll` to `Assembly-CSharp.dll.bak`.
2. **Patch 1 — Infinite / Super Jump (`PlayerController.Jump`)**:
   - Locate method `Jump` (RVA: `0x2668`).
   - Remove/NOP out the branch condition that aborts when `isGrounded == false`:
     ```text
     IL_000e: ldfld Field:isGrounded
     IL_0013: ldc.i4.0
     IL_0014: ceq
     IL_0018: brfalse.s -> NOP / replace jump condition
     ```
   - Replace `jumpForce` operand with a super-jump constant (e.g., `50.0f`).
3. **Patch 2 — Fall Protection (`PlayerController.Update`)**:
   - Locate `deathY` comparison at `IL_00ee` in `Update` (RVA: `0x24d0`).
   - Change threshold from `-10.0f` to `-99999.0f` or NOP out `PlayerDied()`.
4. **Execution & Verification**:
   - Run `Game.exe` on Windows.
   - Fly effortlessly across the map to trigger all 10 coins.
   - Land at `FlagSign`, press `E`, and observe the decrypted flag on the GUI dialogue.

---

### Track 2: Dynamic Analysis with x64dbg & dnSpy

For players preferring dynamic memory manipulation at runtime.

#### Track 2A: x64dbg (Native Unmanaged Debugger)
1. **Launch**:
   ```powershell
   & "G:\ReverseEngineeringTools\x64dbg-2026.05.27\x64\x64dbg.exe" "\\wsl.localhost\Ubuntu\home\kaizo\thryvectf\rev\just_jump\Just_Jump\Game.exe"
   ```
2. **Breakpoint Setup**:
   - Set breakpoint on `UnityPlayer.dll` or `mono-2.0-bdwgc.dll!mono_runtime_invoke`.
   - Trace when the Mono runtime invokes `PlayerController::Update`.
3. **Memory Patching**:
   - Locate player position vectors in the heap / memory map.
   - Freeze player Y-coordinate or patch the linear velocity register to float upwards.

#### Track 2B: dnSpy (Managed Unity Debugger)
1. Open `Assembly-CSharp.dll` in **dnSpy (x64)**.
2. Select **Debug $\to$ Attach to Process** $\to$ choose `Game.exe`.
3. Set a breakpoint in `SignInteraction.OpenDialogue()`.
4. When pressing `E` at the sign, hit the breakpoint and edit `ChallengeAPI.Instance.CollectedCoins` directly to `10`.
5. Continue execution (`F5`) to trigger `RequestFlagFromServer()`.

---

### Track 3: Local Offline Verification Server

If practicing in an offline environment where the challenge author's ngrok tunnel is closed:

1. **Build a Local Mock Server**:
   Create a lightweight Python HTTP server on `localhost:8080` replicating the endpoint logic:
   - `POST /api/session/start` $\to$ returns `{"success": true, "sessionId": "local_mock_session"}`.
   - `POST /api/coin/collect` $\to$ records collected coin IDs `1..10`.
   - `POST /api/finish` $\to$ validates all 10 coins and returns the local flag.
2. **Patch Server URL in `ChallengeAPI`**:
   - Modify the string constructor in `ChallengeAPI..ctor` (`0x22ac`):
     ```text
     "https://2867-212-34-11-92.ngrok-free.app"  ===>  "http://127.0.0.1:8080"
     ```
3. **Run Full End-to-End Game Flow**:
   - Start local mock server.
   - Launch `Game.exe`, collect coins, and verify full dialogue display.

---

## 3. Execution Checklist & Deliverables

| Task | Description | Status |
| :--- | :--- | :--- |
| **T1: Triage & Decompilation** | Disassembled `Assembly-CSharp.dll` and inspected `Game.exe` via GhidraMCP. | ✅ Complete |
| **T2: Scene Extraction** | Mapped all 10 coin entities and sign parameters from `level1`. | ✅ Complete |
| **T3: Artifact Generation** | Created target note, solve log, and API simulator script. | ✅ Complete |
| **T4: Automated IL Patcher** | Created `patch_game_assembly.py` for automated bytecode patching. | ✅ Complete |
| **T5: Mock Server** | Created `mock_verification_server.py` for offline testing. | ✅ Complete |
