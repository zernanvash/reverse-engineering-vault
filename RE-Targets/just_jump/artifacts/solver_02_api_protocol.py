#!/usr/bin/env python3
"""Replay the binary-observed just_jump challenge protocol."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_BASE_URL = "https://2867-212-34-11-92.ngrok-free.app"
DEFAULT_TRANSCRIPT = Path(
    "/home/kaizo/reverse-engineering-vault/RE-Targets/just_jump/"
    "artifacts/api_protocol_transcript.json"
)


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: "<REDACTED_SESSION_ID>" if key == "sessionId" else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def post_json(base_url: str, endpoint: str, payload: dict[str, Any], timeout: float):
    url = base_url.rstrip("/") + endpoint
    request = urllib.request.Request(
        url,
        data=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status
            raw_body = response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        status = exc.code
        raw_body = exc.read().decode("utf-8", errors="replace")

    try:
        body = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"{endpoint} returned HTTP {status} with non-JSON body: {raw_body!r}") from exc

    record = {
        "endpoint": endpoint,
        "httpStatus": status,
        "request": redact(payload),
        "response": redact(body),
    }
    if status < 200 or status >= 300:
        raise RuntimeError(f"{endpoint} returned HTTP {status}: {body!r}")
    if not isinstance(body, dict):
        raise RuntimeError(f"{endpoint} returned a non-object JSON response")
    return body, record


def write_transcript(path: Path, transcript: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(transcript, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run(base_url: str, transcript_path: Path, timeout: float) -> str:
    transcript: dict[str, Any] = {
        "baseUrl": base_url,
        "authoritative": base_url.rstrip("/") == DEFAULT_BASE_URL,
        "startedAt": datetime.now(timezone.utc).isoformat(),
        "requests": [],
        "status": "IN_PROGRESS",
    }
    try:
        start, record = post_json(base_url, "/api/session/start", {}, timeout)
        transcript["requests"].append(record)
        if start.get("success") is not True:
            raise RuntimeError(f"session start was not successful: {start!r}")
        session_id = start.get("sessionId")
        if not isinstance(session_id, str) or not session_id:
            raise RuntimeError(f"session start did not return sessionId: {start!r}")

        for coin_id in range(1, 11):
            coin, record = post_json(
                base_url,
                "/api/session/coin",
                {"sessionId": session_id, "coinId": coin_id},
                timeout,
            )
            transcript["requests"].append(record)
            if coin.get("success") is not True:
                raise RuntimeError(f"coin {coin_id} was rejected: {coin!r}")

        finish, record = post_json(
            base_url,
            "/api/session/finish",
            {"sessionId": session_id},
            timeout,
        )
        transcript["requests"].append(record)
        if finish.get("success") is not True:
            raise RuntimeError(f"finish was not successful: {finish!r}")
        flag = finish.get("flag")
        if not isinstance(flag, str) or not flag:
            raise RuntimeError(f"finish did not return a flag: {finish!r}")

        transcript["status"] = "SOLVED" if transcript["authoritative"] else "MOCK_ONLY"
        transcript["completedAt"] = datetime.now(timezone.utc).isoformat()
        write_transcript(transcript_path, transcript)
        return flag
    except Exception as exc:
        transcript["status"] = "FAILED"
        transcript["error"] = f"{type(exc).__name__}: {exc}"
        transcript["completedAt"] = datetime.now(timezone.utc).isoformat()
        write_transcript(transcript_path, transcript)
        raise


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--transcript", type=Path, default=DEFAULT_TRANSCRIPT)
    parser.add_argument("--timeout", type=float, default=15.0)
    args = parser.parse_args()
    try:
        flag = run(args.base_url, args.transcript, args.timeout)
    except Exception as exc:
        print(f"[-] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(f"[+] FLAG: {flag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

