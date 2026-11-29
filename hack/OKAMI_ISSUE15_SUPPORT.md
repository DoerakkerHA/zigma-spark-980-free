# OKAMI U100 Plus issue 15: installation and integration

Current behavior and limitations are documented in [Issue15 integration](../docs/ISSUE15-INTEGRATION.md) and [firmware controls](../docs/FIRMWARE-CONTROLS.md).

The installer recognizes the exact client kernel11 firmware and the private Ciccia kernel23 adaptation, preserving native binaries, calibration and reviewed native SSH. The service selects the legacy spatial decoder without prohibiting commands. CleanTime is minutes and CleanArea is square metres; the observer normalizes them. Active maps, cached position/trajectory, saved-map previews, walls, forbidden zones and native restore/clear-all have adapters. Availability depends on valid native data; cached data does not establish measurement freshness or physical completion.

Individual native saved-map deletion and saved/active-map alignment remain unresolved. Experimental manual drive still uses a different device/firmware-specific adapter and is unavailable on Issue15. No MCU change is included. Ciccia component deployment and API checks do not establish compatibility on the client's hardware.

## Historical initial installation validation

The following records describe the initial telemetry-only stage, before the later control and map integration. They are not the current capability policy.

## Validation on 2026-11-29

A single persistent QEMU session was used for ARM tests, full installation,
activation and authenticated HTTP checks. Activation was accepted after checks:

- Existing app/navigation profile regression tests and the new issue15 layout
  and telemetry-only mutation tests passed inside the ARM guest.
- Eight generated-shell firmware cases passed inside QEMU: the original is
  accepted, while altered app, navigation, ygclient, kernel, rootfs, native SSH
  startup and SSH configuration prevent full installation.
- The real installer accepted the original firmware hashes and preserved native SSH.
- Authenticated status returned Standby, battery 93 and NoError from the replay;
  all control capabilities were false and unverified statistics were null.
- Unauthenticated API access returned 401. HTML/JS/CSS matched packaged hashes.
- Map endpoints reported unsupported; command/manual/settings/schedule/map-clear
  requests returned 403. The activation health checks passed before acceptance.
- The boot ID remained unchanged throughout; the VM was deliberately left running.

The lab uses the Ciccia #23 kernel, adapted DTB, simulated Wi-Fi and a finite MCU
replay, with the issue15 native userspace and unmodified original flash backing.
This does not validate booting native kernel #11, physical hardware, fresh MCU
telemetry, cold-boot persistence, upgrade from an older release, or the reported
segmentation fault. Pairing through the desktop wizard was not exercised here.
The original timezone discrepancy (login CST-8 versus a UTC non-login shell)
requires separate validation; no timezone choice or UTC compensation was applied.

Versions: agent V1.46, observer V1.24, maps V1.19, service V1.12, CLI V1.36. This is a development change,
not a published release or a deployment to a physical robot.

## Control investigation and second boot

A second VM booted a synchronized copy of the installed disk. Its new Linux boot
ID, accepted local mode, native app/navigation processes, authenticated web status,
asset hashes and telemetry-only HTTP restrictions were verified. Laboratory Wi-Fi
setup remains part of the harness; this is not validation of physical network
persistence or the original #11 kernel. The original VM stayed open on the same
boot; it was briefly paused only while taking a consistent disk copy.

The old protocol uses SysV `ftok("/",14)`, type 1, a little-endian frame length
followed by the AA03 control frame. Navigation's `app_ctrl_msg_receive_func`
passes it to `CommVSLAM::SendAppControl`, which sends RPC 0x404f and expects 0x4050.
A lab-only tracer attached to all 22 navigation threads and injected one clean
frame. The native thread consumed it; no SIGSEGV was observed. A later dock frame
remained queued, so dock dispatch was NOT validated. A thread snapshot found
`appctl_msg` sleeping with return address 0x20a117, in the RPC response polling
loop. The finite replay does not supply a verified response for these commands.
This establishes a blocked RPC in this lab, not the cause of the physical robot's
reported PC=0 crash. No native executable was patched and controls remain disabled.

CLI V1.36 closes the direct-command gap found during this investigation. Fourteen
mutation requests (including clean, dock, reboot, manual movement and volume)
were rejected in the original ARM guest, with command-queue sender/count/bytes
unchanged; status, version and queue diagnostics remained available. The guarded
CLI was then installed only in that VM, with the previous binary backed up.
The second-boot test used the earlier V1.35 CLI; cold boot of V1.36 is not claimed.

A dynamic lab MCU responder can test this RPC path without physical hardware
(see below). Physical compatibility still needs hardware evidence. Separately,
diagnosing the reported crash needs LR, registers, thread stack and loaded
libraries from the failing setup.
The public issue's PC=0 description alone cannot distinguish a null callback,
library mismatch or corruption. Replacing navigation with another model's binary
is not supported by this evidence.

## Read-only saved maps (2026-11-29)

Agent V1.46 and maps V1.19 expose the original `MAP_0` in Saved maps and, when
there is one saved map, in the main Detailed view. This is a historical saved
snapshot, not a confirmed active map. File slot 0 is kept separate from the old
header's other identifiers. No map selection, renaming, saving a master copy,
restoring, deleting, cleaning or movement is enabled.

The explicit `list-legacy` / `preview-legacy` helper modes accept relo 0 and 1.
Ordinary list/preview and all library/restore entry points keep their existing
format restrictions. The old header is 24 bytes for v0 and 156 bytes for v1;
checksum fields are at 20 and 152 respectively. Native `parse_from_file` at
0x2346c0 zeroes that field and sums bytes through size-5: the final four bytes
are excluded by the vendor algorithm. The decoder follows that behavior and
validates the entire protobuf structure and cell ranges separately. There are
three length-prefixed sections (zones, 16-byte metadata, Grid2D), without v2's
relocation tail. Grid2D contains the occupancy and auxiliary matrices. Existing
file-size, stable-double-read, no-symlink, allocation and preview-size bounds apply.

Both original files were decoded inside the still-running ARM QEMU:
`MAP_0` (relo 1): 720 × 480 cells, 360 × 240 preview;
`map` (relo 0): 160 × 240 cells. The latter was tested via a disposable copy;
it is not silently substituted for an active map or added to the robot's catalog.
The saved preview uses the existing grid orientation and occupancy palette.

Tests in QEMU cover versions 0/1/2/6/7, known pixel values, truncated files,
incorrect checksum/lengths, malformed protobuf, dimensions and cell limits.
Authenticated HTTP catalog/preview, asset hash and mutation rejection passed.
Original map hashes, native identities and the original Linux boot ID remained
unchanged. The UI removes editing actions for this read-only catalog. Only the
agent was restarted; the VM remains open. Backups of the three replaced files
are in `/root/zigma-free/maps-before-v119` in this QEMU guest.

Live position and trajectory remain explicitly unavailable: no validated passive
RAM layout/alignment has been established, and this session has no observed live
map/path JSON. A saved occupancy file does not supply a current robot position.
No control/segfault investigation was performed during this map task. These are
local development changes, not a physical deployment or published release.

## Dynamic MCU responses in QEMU (2026-11-29)

A separate private QEMU SPI model now answers the native `0x404f` clean, pause
and dock requests with correlated `0x4050` responses. It validates framing,
CRC, the native command and lengths, maintains response sequence/acknowledgment
fields, and bounds its queue. Unknown or malformed commands are not acknowledged
as success. The first supported dynamic request ends bootstrap replay, so its
captured responses cannot satisfy subsequent test requests.

Twenty-four consecutive requests completed in the unmodified native navigation
process, with no pending RPC or queued command after each. Boot ID, native
process identities and executable hashes stayed unchanged. Protocol tests also
passed inside ARM QEMU; all 5,341 parsed capture CRCs matched. The original
long-running VM and the separate MCU-test VM remain open.

This implements a simulated response, not physical MCU firmware or sensor/motor
physics. It does not provide fresh movement telemetry, pose, map editing,
cleaning or docking confirmation. Public CLI/API telemetry-only guards remain
enabled. No physical robot was accessed, no native executable patched, and
no segfault investigation resumed.

## Native relocation reference (2026-11-29)

Observer V1.25 and agent V1.47 add passive Issue15 navigation metadata selected
by exact executable hash. `native_map_reference` exposes the cached reference
published by the native Relocation object, map validity and relocalization.
The reader requires initialized, stable data and rejects invalid flags, IDs
and nonfinite/out-of-range pose values. A valid pose uses the native wrapped
heading correction and remains in the `native_relocation` coordinate frame.

The reference is separate from saved-file slots and from the aligned
`navigation_pose` used for map markers. It explicitly has unknown measurement
time, `live:false`, no associated saved file and no established raster alignment.
The API drops reference samples older than 15 seconds or dated in the future.
Saved maps remain read-only; a cached reference is shown as unmatched to the file.

In the original QEMU session, navigation reports reference12 while the saved
file is MAP_0, and relocalization is false. The reader correctly withholds pose.
ARM tests cover positive pose fixtures/heading, invalid guards/flags/IDs/floats,
truncation, wrong profile and stale/future API samples. Existing navigation
profiles and mutation guards pass; actual authenticated status/catalog/preview,
web asset, native identities, boot and saved-file hashes were verified.
Only our observer and agent restarted; the original VM remains open.

This is a first passive spatial adapter, not completed live-map support.
Reference-to-file correspondence, raster alignment, live position/path and
old-protocol map editing/movement remain to be implemented and validated.
No physical robot was accessed or modified.
