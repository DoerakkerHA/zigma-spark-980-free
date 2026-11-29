#!/bin/sh
# Run on the robot; bounded read-only diagnostic, no commands sent to navigation.
set -eu
umask 077
cd "$(dirname "$0")"
seconds=${1:-120}
case "$seconds" in ''|*[!0-9]*) echo 'Duration must be 1..180 seconds' >&2; exit 2;; esac
[ "$seconds" -ge 1 ] && [ "$seconds" -le 180 ] || exit 2
set -- $(pidof demo_rplidar)
[ "$#" -eq 1 ] || { echo 'Expected exactly one demo_rplidar process' >&2; exit 3; }
pid=$1
expected=dc9fb51d8858cdd83856faf0ab889edb588c0ded3a39f6b70b27aafbe4fcfade
actual=$(sha256sum "/proc/$pid/exe" | cut -d ' ' -f1)
[ "$actual" = "$expected" ] || { echo 'Unsupported navigation binary; nothing captured.' >&2; exit 4; }
sha256sum -c SHA256SUMS >/dev/null || { echo 'Kit checksum failed' >&2; exit 4; }
start=$(sed 's/.*) //' "/proc/$pid/stat" | awk '{print $20}')
out=$(mktemp -d /tmp/xstyle-pose.XXXXXX)
cat /proc/sys/kernel/random/boot_id > "$out/boot-id.txt"
printf '%s\n' "nav_sha256=$actual" "pid=$pid" "start_ticks=$start" "requested_seconds=$seconds" > "$out/identity.txt"
echo "Capturing for $seconds seconds. Start cleaning with your usual controls; do not reboot."
echo "Output directory: $out"
rc=0
./pose-probe-arm "$pid" "$start" "$seconds" > "$out/samples.jsonl" || rc=$?
printf '%s\n' "$rc" > "$out/exit-code.txt"
# Record post-capture identity; do not silently accept a native restart.
if [ ! -r "/proc/$pid/stat" ]; then rc=6
else
 after=$(sed 's/.*) //' "/proc/$pid/stat" | awk '{print $20}')
 [ "$after" = "$start" ] || rc=6
 final=$(sha256sum "/proc/$pid/exe" | cut -d ' ' -f1)
 [ "$final" = "$expected" ] || rc=6
fi
printf '%s\n' "$rc" > "$out/exit-code.txt"
archive="$out.tar.gz"
tar -czf "$archive" -C /tmp "${out##*/}"
echo "Capture exit code: $rc. Send this file: $archive"
exit "$rc"
