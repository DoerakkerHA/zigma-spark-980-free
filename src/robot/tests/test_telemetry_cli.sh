#!/bin/sh
# Compatibility entrypoint: command availability is tested with mocked IPC.
# Never run real movement/reboot commands to test rejection.
set -eu
cd "$(dirname "$0")/.."
exec make test-setfan
