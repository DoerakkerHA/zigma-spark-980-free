# Hacking the Zigma Spark-980

This directory documents how we gained access to the robot and includes the
UART tool and original boot capture used in that investigation. For the regular
Zigma Free setup, follow the [installation guide](../installer/README.md).

## Suggested reading order

1. [How we hacked it](HISTORY.md): the investigation, from the UART console and
   SPI flash to SSH through Wi-Fi pairing, the cloud Wi-Fi shutdown command,
   and local control, maps and LiDAR.
2. [Manual SSH access](MANUAL-HACK.md): the software-only pairing procedure for
   compatible factory firmware, plus a pointer to UART recovery. This guide
   stops at SSH access.
3. [UART console tool](zigma_uart_console.py): an interactive host-side terminal
   at 115200 baud, 8N1. The first Enter sends the unlock frame once; subsequent
   input passes through to the robot. See the
   [UART instructions](HISTORY.md#getting-the-uart-console-back) before use.
4. [Original UART boot capture](uart-boot-original.txt): the stock boot output
   referenced by the history, including U-Boot, kernel startup and native
   services. It is a historical capture, not a log of your current installation.
5. [The amazing recovery of a corrupted executable from issue #15](ISSUE15-EXECUTABLE-RECOVERY.md):
   reconstructing a missing 4-KiB Ceres page from another firmware build, with
   exact offsets, pointer translation and the owner-confirmed return to cleaning.

## Cloud command capture

[Capturing the Wi-Fi shutdown command](WIFI-SHUTDOWN-CAPTURE.md) explains the
PC reproduction script, its editable fictitious connection settings and how to
interpret the result without executing the received command.

**Verified on 3 December 2026:** the service returned the exact Wi-Fi deletion
command using `region: eu-central-1`, `App_Type: Zigma`, a completely fictitious
`spark-980-…` device name and a fictitious 64-character hexadecimal token.
No genuine robot credentials were used, no physical robot was accessed, and
the received command was never executed. The
[Python script](capture_wifi_shutdown.py) includes the tested public defaults;
see the [dated results](WIFI-SHUTDOWN-CAPTURE.md#live-verification--2026-12-03)
for the response comparison and limits of this check. It does not establish
that tokens must be hexadecimal or that the service will keep behaving this way.

## Related technical documentation

- [Firmware variant dossiers](../robot-variants/README.md): exact firmware
  identities, hardware layouts, supported features and known limitations.
- [Wake implementation and limits](../src/robot/WAKE.md): the experimental
  clean/pause sequence, recovery, concurrency and exit codes.
- [Saved-map decoding and restoration](../src/README.md#saved-map-decoder-v113),
  including the [pending-restoration guard](../src/README.md#pending-map-restoration-guard).
- [Pairing DHCP handover](../installer/PAIRING_DHCP_HANDOVER.md): how the
  installer transitions from native pairing networking to local mode.
