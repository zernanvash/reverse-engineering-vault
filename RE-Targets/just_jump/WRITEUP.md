# Complete Reverse Engineering Writeup: `just_jump` (ThryveCTF 2026)

---

## 1. Challenge Overview

- **Challenge Name**: `just_jump`
- **Category**: Reverse Engineering / Game Hacking
- **Target Platform**: Windows x86-64 / Unity Mono Engine (.NET CIL)
- **Target Files**:
  - `Game.exe`: Native 64-bit Unity bootstrapper executable
  - `UnityPlayer.dll`: Official Unity engine core
  - `My project_Data/Managed/Assembly-CSharp.dll`: Primary game scripts & network logic
  - `My project_Data/level1`: Main gameplay scene containing platforms, coins, and the flag sign

---

## 2. Initial Triage & Architecture Analysis

When dealing with Unity game reverse engineering, the game's architecture dictates where the logic lives:
1. **IL2CPP Games**: C# code is compiled ahead-of-time to native C++ machine code, requiring `global-metadata.dat` and `GameAssembly.dll` reconstruction (e.g., via Il2CppDumper or Ghidra).
2. **Mono Games**: C# code is preserved as Common Intermediate Language (CIL) bytecode inside `My project_Data/Managed/Assembly-CSharp.dll`, making it fully recoverable via .NET decompilation.

In `just_jump`, the presence of `MonoBleedingEdge/` and `Assembly-CSharp.dll` confirms it is a **Mono-based Unity game**.

### Ghidra / GhidraMCP Inspection of `Game.exe`
Using GhidraMCP to analyze `Game.exe`:
- **Image Base**: `0x140000000`
- **Entry Point**: `0x140001264` (`entry`)
- **Decompilation**:
  ```c
  void entry(void) {
    __security_init_cookie();
    __scrt_common_main_seh();
    return;
  }
  ```
- **Imports**: Imports `UnityMain2` from `UnityPlayer.dll`.
- **Verdict**: `Game.exe` contains no obfuscation, anti-debug hooks, or custom ciphers; it is a standard thin launcher that hands control over to the Unity Engine.

---

## 3. Dissecting the Game Logic (`Assembly-CSharp.dll`)

Decompiling the C# assemblies reveals the core gameplay and verification components:

### 1. `PlayerController`
Manages 2D physics movement, collisions, and jumping:
- `moveSpeed = 5.0f`
- `jumpForce = 12.0f`
- `superJumpForce = 20.0f`
- `deathY = -10.0f` (triggers `PlayerDied()` if the player falls off a platform)

### 2. `ServerCoin`
Attached to 10 coin GameObjects throughout `level1`:
- Each coin is assigned a specific `coinId` ($1 \le \text{coinId} \le 10$).
- When the player enters the coin's trigger collider:
  ```csharp
  public void OnTriggerEnter2D(Collider2D other) {
      if (other.CompareTag("Player") && !collecting) {
          collecting = true;
          ChallengeAPI.Instance.CollectCoin(this.coinId, (success, msg) => {
              if (success) {
                  this.spriteRenderer.enabled = false;
                  Destroy(this.gameObject, destroyDelay);
              }
          });
      }
  }
  ```

### 3. `SignInteraction` & `FlagSign`
Located at the end of the platforming obstacle course:
- Prompts `"Press E to read"` when the player is nearby.
- Pressing `E` checks the collected coin count:
  ```csharp
  if (ChallengeAPI.Instance.CollectedCoins < 10) {
      DisplayMessage("Collect all coins first: " + ChallengeAPI.Instance.CollectedCoins + "/10");
  } else {
      ChallengeAPI.Instance.RequestFlag((success, flagOrMsg) => {
          if (success) {
              DisplayFlag(flagOrMsg);
          } else {
              DisplayMessage("The sign rejects you...\n\n" + flagOrMsg);
          }
      });
  }
  ```

---

## 4. Reverse Engineering the Network Protocol (`ChallengeAPI`)

The challenge utilizes an authoritative remote verification REST server at `https://2867-212-34-11-92.ngrok-free.app`:

```mermaid
sequenceDiagram
    autonumber
    actor Player as Game Client / Solver
    participant Server as Challenge Backend API

    Player->>Server: POST /api/session/start {}
    Server-->>Player: {"success": true, "sessionId": "<uuid>"}

    loop For each Coin (1 to 10)
        Player->>Server: POST /api/coin/collect {"sessionId": "<uuid>", "coinId": k}
        Server-->>Player: {"success": true, "collected": k, "remaining": 10 - k}
    end

    Player->>Server: POST /api/finish {"sessionId": "<uuid>"}
    Server-->>Player: {"success": true, "flag": "Thryve{...}"}
```

### Endpoints Specification:
1. **Session Initialization**:
   - `POST /api/session/start`
   - Request Body: `{}`
   - Response: `{"sessionId": "<token>", "success": true, "expiresIn": ..., "requiredCoins": 10}`

2. **Coin Collection**:
   - `POST /api/coin/collect`
   - Request Body: `{"sessionId": "<token>", "coinId": <int: 1..10>}`
   - Response: `{"success": true, "collected": <int>, "remaining": <int>}`

3. **Flag Retrieval**:
   - `POST /api/finish`
   - Request Body: `{"sessionId": "<token>"}`
   - Response: `{"success": true, "flag": "<FLAG_STRING>"}`

---

## 5. Solving Strategies

There are two primary ways to solve this challenge:

### Approach A: Game Client Patching (dnSpy / Harmony)
Since the challenge requires collecting all 10 coins and touching the sign:
1. Open `Assembly-CSharp.dll` in dnSpy.
2. Modify `PlayerController.Jump()` or `PlayerController.FixedUpdate()` to increase `jumpForce` (e.g., from `12.0f` to `50.0f` or enable infinite jumps by removing `isGrounded` check).
3. Save the patched `Assembly-CSharp.dll`.
4. Run `Game.exe`, jump directly to all 10 platforms to collect coins 1..10, then interact with `FlagSign` to display the flag on screen.

### Approach B: Direct API Simulation
Using Python to execute the protocol sequentially:
```python
import urllib.request, json

BASE = "https://2867-212-34-11-92.ngrok-free.app"

def post(endpoint, data):
    req = urllib.request.Request(
        BASE + endpoint,
        data=json.dumps(data).encode(),
        headers={'Content-Type': 'application/json'}
    )
    return json.loads(urllib.request.urlopen(req).read())

# 1. Start Session
sess = post("/api/session/start", {})["sessionId"]

# 2. Collect 10 coins
for cid in range(1, 11):
    post("/api/coin/collect", {"sessionId": sess, "coinId": cid})

# 3. Get Flag
flag = post("/api/finish", {"sessionId": sess})["flag"]
print("FLAG:", flag)
```

---

## 6. Summary & Artifacts

- **Target Note**: [`_TARGET_NOTE.md`](file:///home/kaizo/reverse-engineering-vault/RE-Targets/just_jump/_TARGET_NOTE.md)
- **Solve Log**: [`_SOLVE_LOG.md`](file:///home/kaizo/reverse-engineering-vault/RE-Targets/just_jump/_SOLVE_LOG.md)
- **Approach Plan**: [`approaches/approach_01_static_game_analysis.md`](file:///home/kaizo/reverse-engineering-vault/RE-Targets/just_jump/approaches/approach_01_static_game_analysis.md)
- **Protocol Simulator Script**: [`artifacts/solver_api_simulator.py`](file:///home/kaizo/reverse-engineering-vault/RE-Targets/just_jump/artifacts/solver_api_simulator.py)
