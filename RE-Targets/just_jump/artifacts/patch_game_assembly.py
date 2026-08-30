#!/usr/bin/env python3
"""
Automated Game Assembly Patcher for 'just_jump' (ThryveCTF 2026)

This script patches 'Assembly-CSharp.dll' to:
1. Enable infinite jumps by NOP'ing out the grounded check in PlayerController.Jump
2. Increase jump force from 12.0f to 35.0f for effortless flying across platforms
3. Disable fall death by patching the deathY check in PlayerController.Update
4. Optionally redirect ChallengeAPI serverUrl to a local mock server
"""

import os
import shutil
import struct

ASSEMBLY_PATH = "/home/kaizo/thryvectf/rev/just_jump/Just_Jump/My project_Data/Managed/Assembly-CSharp.dll"
BACKUP_PATH = "/home/kaizo/thryvectf/rev/just_jump/Just_Jump/My project_Data/Managed/Assembly-CSharp.dll.bak"

def patch_assembly(target_path=ASSEMBLY_PATH, backup_path=BACKUP_PATH, redirect_local=False):
    if not os.path.exists(target_path):
        print(f"[-] Error: Assembly not found at {target_path}")
        return False

    # 1. Create backup if it doesn't exist
    if not os.path.exists(backup_path):
        shutil.copy2(target_path, backup_path)
        print(f"[+] Backup created at {backup_path}")

    with open(backup_path, "rb") as f:
        data = bytearray(f.read())

    print(f"[*] Patching {target_path} (size: {len(data)} bytes)...")

    # -------------------------------------------------------------
    # Patch 1: PlayerController.Jump (RVA 0x2668)
    # Original CIL:
    # 02           ldarg.0
    # 7B 1D 00 00 04  ldfld isGrounded
    # 16           ldc.i4.0
    # FE 01        ceq
    # 0A           stloc.0
    # 06           ldloc.0
    # 2C 06        brfalse.s +6 (to jump execution)
    # 2B 3D        br.s +61 (return)
    #
    # We replace the grounded branch sequence with NOPs (0x00)
    # so Spacebar always triggers the jump force.
    # -------------------------------------------------------------
    ground_pattern = bytes([0x02, 0x7B, 0x1D, 0x00, 0x00, 0x04, 0x16, 0xFE, 0x01, 0x0A, 0x06, 0x2C])
    idx = data.find(ground_pattern)
    if idx != -1:
        print(f"[+] Found isGrounded check in Jump at offset {hex(idx)}")
        # NOP out the conditional branch to always allow jumping
        # Replace ceq, stloc, ldloc, brfalse.s with NOPs
        for i in range(idx + 6, idx + 14):
            data[i] = 0x00  # NOP
        print("[+] isGrounded check NOP'd out (Infinite Jump Enabled)")
    else:
        print("[!] Warning: isGrounded pattern not matched directly.")

    # -------------------------------------------------------------
    # Patch 2: Increase default jumpForce in PlayerController..ctor
    # 22 00 00 40 41  ldc.r4 12.0f
    # We change 12.0f (0x41400000) to 35.0f (0x420c0000)
    # -------------------------------------------------------------
    jump_force_pattern = struct.pack("<f", 12.0)
    super_jump_val = struct.pack("<f", 35.0)
    idx_jf = data.find(jump_force_pattern)
    if idx_jf != -1:
        data[idx_jf:idx_jf+4] = super_jump_val
        print(f"[+] Boosted jumpForce from 12.0f to 35.0f at offset {hex(idx_jf)}")

    # -------------------------------------------------------------
    # Patch 3: Disable deathY fall trigger (-10.0f -> -99999.0f)
    # -------------------------------------------------------------
    death_y_pattern = struct.pack("<f", -10.0)
    safe_y_val = struct.pack("<f", -99999.0)
    idx_dy = data.find(death_y_pattern)
    if idx_dy != -1:
        data[idx_dy:idx_dy+4] = safe_y_val
        print(f"[+] Patched deathY from -10.0f to -99999.0f at offset {hex(idx_dy)}")

    # -------------------------------------------------------------
    # Patch 4 (Optional): Redirect serverUrl to localhost
    # -------------------------------------------------------------
    if redirect_local:
        old_url = "https://2867-212-34-11-92.ngrok-free.app".encode("utf-16le")
        new_url = "http://127.0.0.1:8080".encode("utf-16le").ljust(len(old_url), b"\x00")
        if old_url in data:
            data = bytearray(data.replace(old_url, new_url))
            print("[+] Redirected serverUrl to http://127.0.0.1:8080")

    # Write patched assembly
    with open(target_path, "wb") as f:
        f.write(data)

    print(f"[+] Successfully wrote patched binary to {target_path}")
    return True

if __name__ == "__main__":
    patch_assembly()
