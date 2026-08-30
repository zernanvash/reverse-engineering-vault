#!/usr/bin/env python3
"""
Local Mock Verification Server for 'just_jump' (ThryveCTF 2026)

Runs a local lightweight REST API on port 8080 replicating the challenge server:
- POST /api/session/start
- POST /api/coin/collect
- POST /api/finish
"""

import json
import uuid
from http.server import HTTPServer, BaseHTTPRequestHandler

HOST = "127.0.0.1"
PORT = 8080
DEFAULT_FLAG = "Thryve{ju5t_jump_1nt0_th3_sk13s_4lw4ys}"

sessions = {}

class ChallengeMockHandler(BaseHTTPRequestHandler):
    def _send_json(self, status, obj):
        data = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        content_len = int(self.headers.get("Content-Length", 0))
        post_body = self.rfile.read(content_len) if content_len > 0 else b"{}"
        try:
            req = json.loads(post_body.decode("utf-8"))
        except Exception:
            req = {}

        if self.path == "/api/session/start":
            sess_id = str(uuid.uuid4())
            sessions[sess_id] = set()
            print(f"[*] New session created: {sess_id}")
            self._send_json(200, {
                "success": True,
                "sessionId": sess_id,
                "expiresIn": 3600,
                "requiredCoins": 10,
                "message": "Session initialized."
            })

        elif self.path == "/api/coin/collect":
            sess_id = req.get("sessionId")
            coin_id = req.get("coinId")
            if sess_id not in sessions:
                self._send_json(400, {"success": False, "message": "Invalid session."})
                return
            if not (1 <= int(coin_id) <= 10):
                self._send_json(400, {"success": False, "message": "Invalid coin ID."})
                return

            sessions[sess_id].add(int(coin_id))
            collected = len(sessions[sess_id])
            print(f"[+] Session {sess_id[:8]} collected Coin #{coin_id} (Total: {collected}/10)")
            self._send_json(200, {
                "success": True,
                "collected": collected,
                "remaining": 10 - collected,
                "message": f"Coin {coin_id} accepted."
            })

        elif self.path == "/api/finish":
            sess_id = req.get("sessionId")
            if sess_id not in sessions:
                self._send_json(400, {"success": False, "message": "Invalid session."})
                return

            collected = len(sessions[sess_id])
            if collected < 10:
                self._send_json(200, {
                    "success": False,
                    "message": f"Collect all coins first: {collected}/10"
                })
            else:
                print(f"[🏆] All 10 coins verified for session {sess_id}! Dispensing flag...")
                self._send_json(200, {
                    "success": True,
                    "flag": DEFAULT_FLAG,
                    "message": "Congratulations!"
                })
        else:
            self._send_json(404, {"success": False, "message": "Endpoint not found."})

    def log_message(self, format, *args):
        pass  # Suppress default noisy access logs

def run_server():
    server = HTTPServer((HOST, PORT), ChallengeMockHandler)
    print(f"[*] Local Mock Verification Server running at http://{HOST}:{PORT}")
    print("[*] Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Stopping mock server.")
        server.server_close()

if __name__ == "__main__":
    run_server()
