# Approach 01 — Unity Static Engine & Network Architecture Analysis

**Slug**: static_game_analysis
**Status**: FAILED — analysis completed, but no flag was authoritatively verified
**Confidence**: HIGH
**Estimated Time**: 15 min
**Tier**: 2
**Tools**: Ghidra / GhidraMCP, `dnfile`, `dncil`, `UnityPy`, Python

---

## Evidence Basis

- `Game.exe` entry point `140001264` delegates directly to `UnityMain2` in `UnityPlayer.dll`.
- Managed directory contains standard Unity Mono assemblies with `Assembly-CSharp.dll` containing player scripts and challenge networking.
- Scene assets (`level1`, `sharedassets1.assets`) contain `Player`, 10 `ServerCoin` instances, and `FlagSign`.

---

## Strategy

1. Disassemble and decompile all classes in `Assembly-CSharp.dll` (`ChallengeAPI`, `PlayerController`, `ServerCoin`, `SignInteraction`, `SecretPlatform`, `PlatformTracker`).
2. Analyze the state machine governing coin collection and flag unlocking.
3. Map scene objects and IDs from `level1` assets using `UnityPy`.
4. Reconstruct the complete interaction protocol between the game client and verification backend.

---

## Steps

1. Inspect `Game.exe` in GhidraMCP to verify no native hooks or packers exist.
2. Disassemble CIL methods in `Assembly-CSharp.dll` with `dnfile` / `dncil`.
3. Inspect `ChallengeAPI` network coroutines (`StartServerSession`, `CollectCoinRequest`, `FinishRequestCoroutine`, `PostJson`).
4. Trace `ServerCoin.OnTriggerEnter2D` and `SignInteraction.RequestFlagFromServer`.
5. Extract serialized parameters from `level1` scene objects using `UnityPy`.

---

## Expected Output

Full architectural blueprint of the game's validation logic, coin tracking, and flag delivery mechanism.
