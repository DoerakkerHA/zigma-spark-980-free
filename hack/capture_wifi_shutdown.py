#!/usr/bin/env python3
"""Reproduce the observed cloud reply without connecting to the robot.

The received command is compared, never printed or executed.
"""

import argparse
import hashlib
import json
import math
import sys
import urllib.parse

from websockets.sync.client import connect


# Editable connection settings. Region/app match the original Zigma client.
# Device identity and hexadecimal token are fictitious, not robot credentials.
CLOUD_URL = "wss://zigma.iot.grit-cloud.com/"
CONFIG = {
    "thing_name": "spark-980-02-00-00-00-00-01",
    "region": "eu-central-1",
    "App_Type": "Zigma",
    "token": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
}

EXPECTED_CMD = (
    "rm -rf /root/yg/etc/wpa_supplicant.conf && "
    "killall wpa_supplicant && killall ygclient"
)
ROBOT_CAPTURE_SHA256 = "779b16e5bf0d4d59e4ea428c6da5fd018ab8dd71f039c1320addcecb98361c98"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=18.0)
    args = parser.parse_args()

    if not math.isfinite(args.timeout) or not 0 < args.timeout <= 300:
        parser.error("--timeout must be greater than 0 and at most 300 seconds")
    cfg = CONFIG
    if not isinstance(cfg, dict) or any(
        not isinstance(cfg.get(key), str) or not cfg[key].strip()
        for key in ("thing_name", "region", "App_Type", "token")
    ):
        raise ValueError("Invalid CONFIG connection fields")
    url = CLOUD_URL + urllib.parse.quote(
        cfg["thing_name"], safe=""
    )
    headers = {
        "api-version": "1.0",
        "region": str(cfg["region"]),
        "app-info": str(cfg["App_Type"]),
        "token": str(cfg["token"]),
    }
    request = {
        "version": "1.0",
        "region": cfg["region"],
        "packet_type": "update_shadow",
        "data": {},
    }

    print("Opening WebSocket from this PC...", flush=True)
    with connect(
        url,
        additional_headers=headers,
        compression=None,
        user_agent_header=None,
        proxy=None,
        open_timeout=8,
        ping_interval=None,
        close_timeout=1,
        max_size=1024 * 1024,
    ) as websocket:
        print("WebSocket connected; sending one empty update_shadow...", flush=True)
        websocket.send(json.dumps(request, separators=(",", ":")))
        print("Request sent; waiting for the first reply...", flush=True)
        frame = websocket.recv(timeout=args.timeout)

    raw = frame.encode("utf-8") if isinstance(frame, str) else frame
    digest = hashlib.sha256(raw).hexdigest()
    reply = json.loads(raw)
    if not isinstance(reply, dict):
        raise ValueError("Expected an object reply")
    data = reply.get("data")
    if isinstance(data, str):
        data = json.loads(data)

    print(f"Received {len(raw)} bytes; SHA-256: {digest}")
    print(f"Device notification: {reply.get('packet_type') == 'general_2_device'}")
    print(f"Upload-log notification: {isinstance(data, dict) and data.get('Notify_Info') == 'upload_log'}")
    print(f"Identical to robot capture: {digest == ROBOT_CAPTURE_SHA256}")
    print(
        "Contains exact Wi-Fi deletion command: "
        f"{isinstance(data, dict) and data.get('CMD') == EXPECTED_CMD}"
    )
    print("No received command was executed or saved.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        # Never print an exception that might include a token or device ID.
        print(f"Cloud reproduction failed: {type(exc).__name__}", file=sys.stderr)
        sys.exit(1)
