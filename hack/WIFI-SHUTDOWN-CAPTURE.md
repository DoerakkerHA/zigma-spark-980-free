# Capturing the Wi-Fi shutdown command from a PC

The command we called “auto-destruct” deleted the robot's saved Wi-Fi
configuration and stopped its Wi-Fi and cloud processes. It did not erase the
whole firmware. The [investigation history](HISTORY.md#we-caught-the-wi-fi-shutdown-command)
describes the original capture on Caccamora.

[capture_wifi_shutdown.py](capture_wifi_shutdown.py) adapts the PC reproduction
script used in that investigation. It connects to the Zigma cloud using the original region/app fields and a fictitious identity and token, sends one empty `update_shadow` message, receives one WebSocket frame,
and compares it with the historical reply. It never executes, forwards to a
robot, or saves the received command.

## Requirements

- Python 3.10 or later on your computer.
- `websockets` 15.0.1, the version used for the offline checks below.

## Connection settings

Edit `CLOUD_URL` and `CONFIG` near the top of the script if needed.
`CONFIG` contains `thing_name`, `region`, `App_Type`, and `token`.
The defaults use `region: eu-central-1` and `App_Type: Zigma`, matching the
original client. The `thing_name` is a completely fictitious
`spark-980-02-00-00-00-00-01`, and the token is a fictitious 64-character
hexadecimal string. No robot configuration file, real device identity or real
token is needed. There is no `--config` option.

These exact public defaults received the Wi-Fi shutdown command in the live
check documented below. This is not authentication with genuine robot credentials.

The script targets `wss://zigma.iot.grit-cloud.com/`; it is not a generic
Redmond or other-brand cloud client.

## Run from the repository root

```sh
python3 -m venv /tmp/zigma-cloud-capture-venv
/tmp/zigma-cloud-capture-venv/bin/python -m pip install websockets==15.0.1
/tmp/zigma-cloud-capture-venv/bin/python hack/capture_wifi_shutdown.py --timeout 18
```

Running this command contacts the vendor service once with the values from
`CONFIG`. It sends a request rather than passively intercepting traffic.
The script neither connects to nor changes a robot.

TLS certificate verification stays enabled. There are no automatic retries.
The receive timeout defaults to 18 seconds and accepts values up to 300.
Only the first response frame is inspected, with a maximum size of 1 MiB.

## What the result means

The program prints the response size and SHA-256, whether it is a
`general_2_device` / `upload_log` notification, whether the entire frame matches
the historical capture, and whether `CMD` exactly equals:

```text
rm -rf /root/yg/etc/wpa_supplicant.conf && killall wpa_supplicant && killall ygclient
```

That block is evidence to inspect, not a command to run.

The historical full-frame SHA-256 is
`779b16e5bf0d4d59e4ea428c6da5fd018ab8dd71f039c1320addcecb98361c98`.
A different frame hash can still contain the same command; the script reports
those two comparisons separately. It supports `data` as either an object or
an encoded JSON string.

Exit status 0 means the first frame was parsed and compared, even if no match
was found. Connection, configuration or response errors return 1; invalid CLI
arguments return 2. Errors print only the exception class to avoid exposing
connection credentials. Neither the raw response nor credentials are printed.

The historical result establishes what the service delivered at that time,
not who initiated it or whether the service still returns it today. A timeout,
another notification or a nonmatching reply does not disprove the original
capture. See the dated live check below for the result with the public defaults.

## Live verification — 2026-12-03

Running the script with the public defaults connected successfully, sent one
empty `update_shadow`, and received a 266-byte frame:

```text
SHA-256: 6f3c1e9c9fdb18696f6bbe70b9f8c3d3c2275b96c87d8692bb4c8f6db7be7657
Device notification: True
Upload-log notification: True
Identical to robot capture: False
Contains exact Wi-Fi deletion command: True
```

The full frame differs from the historical capture, but its `CMD` value is
exactly the same. No received command was executed or saved, and no physical
robot was accessed.

Earlier checks with `example-region` / `example-app` connected but received no
frame within 18 seconds, including with fictitious hexadecimal tokens of 32
and 64 characters. Using `eu-central-1` / `Zigma` with a slightly altered
historical device name and a fictitious 64-character hexadecimal token returned
the command. The subsequent public-default test above confirmed the result
with a fully fictitious device name too.

These checks show that genuine credentials were not needed for this response
with the tested fields. They do not establish which individual field controls
that behavior or whether the token must be hexadecimal: region and app type
changed together, and no non-hexadecimal token was tested with those correct
fields. Service behavior may change after this observation.

## Offline verification

```sh
python3 -m unittest discover -s hack/tests -p 'test_capture_wifi_shutdown.py'
```

Tests use synthetic credentials and a fake WebSocket connection. They check the
request and connection options, both response encodings, mismatches, malformed
responses and invalid input without contacting the vendor or a robot.
