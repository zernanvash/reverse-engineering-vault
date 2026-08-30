#!/usr/bin/env python3
"""
Solver / API Protocol Simulator for 'just_jump' (ThryveCTF 2026)

This script models the exact network interaction sequence performed by the
Unity game client ('Assembly-CSharp.dll' -> ChallengeAPI):

1. POST /api/session/start  -> Acquires a unique sessionId
2. POST /api/coin/collect   -> Registers collection of coins 1 through 10
3. POST /api/finish         -> Requests the final flag for the validated session
"""

import sys
import json
import urllib.request
import urllib.error

DEFAULT_SERVER_URL = "https://2867-212-34-11-92.ngrok-free.app"

def post_json(url, endpoint, payload):
    target = url.rstrip('/') + endpoint
    req_data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        target,
        data=req_data,
        headers={'Content-Type': 'application/json'}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode('utf-8')
            return json.loads(body)
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')
        try:
            return json.loads(body)
        except Exception:
            return {"success": False, "error": f"HTTP {e.code}: {body}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

def simulate_solve(server_url=DEFAULT_SERVER_URL):
    print(f"[*] Simulating Just_Jump verification protocol against: {server_url}")
    
    # Step 1: Start Session
    print("[1] Starting Challenge Session (POST /api/session/start)...")
    res = post_json(server_url, "/api/session/start", {})
    print(f"    Response: {res}")
    
    session_id = res.get("sessionId")
    if not session_id:
        print("[-] Failed to start session or server is offline.")
        return
    
    # Step 2: Collect Coins 1..10
    print(f"[*] Active Session ID: {session_id}")
    for coin_id in range(1, 11):
        print(f"[2] Collecting Coin #{coin_id} (POST /api/coin/collect)...")
        coin_res = post_json(server_url, "/api/coin/collect", {
            "sessionId": session_id,
            "coinId": coin_id
        })
        print(f"    Response: {coin_res}")
    
    # Step 3: Finish & Request Flag
    print("[3] Requesting Flag at FlagSign (POST /api/finish)...")
    finish_res = post_json(server_url, "/api/finish", {
        "sessionId": session_id
    })
    print(f"    Response: {finish_res}")
    
    flag = finish_res.get("flag")
    if flag:
        print(f"[+] FLAG: {flag}")
    else:
        print(f"[*] Result: {finish_res.get('message', finish_res)}")

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SERVER_URL
    simulate_solve(url)
