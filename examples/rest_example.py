"""criterion-kit REST facade example.

Starts the REST server locally, sends one verification request, prints the
verdict, then shuts the server down.

Run:
    pip install criterion-kit
    python examples/rest_example.py

Requires the server extras: pip install "criterion-kit[server]" is not needed
for the core check, but the REST facade needs fastapi + uvicorn:
    pip install fastapi uvicorn
"""

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

PORT = 8399
BASE = f"http://127.0.0.1:{PORT}"
API_KEY = "sk-example-key-1"


def main() -> int:
    env = dict(
        os.environ,
        CRITERION_KIT_API_KEYS=API_KEY,
        CRITERION_KIT_FREE_QUOTA="20",
        CRITERION_KIT_AUDIT_LOG=os.path.join(
            os.path.dirname(__file__), "rest_example_audit.log"
        ),
    )
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "criterion_kit.server.rest:app",
            "--port",
            str(PORT),
            "--log-level",
            "warning",
        ],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        # wait for the server to accept connections
        for _ in range(50):
            try:
                urllib.request.urlopen(f"{BASE}/docs", timeout=1)
                break
            except urllib.error.URLError:
                time.sleep(0.2)
        else:
            print("server did not start")
            return 1

        body = json.dumps(
            {
                "task": "compute the sum: 2277",
                "artifact_text": "sum is 2277",
            }
        ).encode()
        req = urllib.request.Request(
            f"{BASE}/v1/verify",
            data=body,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            report = json.load(resp)

        payload = report.get("payload", {})
        print("all_passed:", payload.get("all_passed"))
        for verdict in payload.get("verdicts", []):
            print(" -", verdict)
        print("quota_remaining:", report.get("quota_remaining"))
        print("envelope_id:", report.get("envelope_id"))
        return 0
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    raise SystemExit(main())
