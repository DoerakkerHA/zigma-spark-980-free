# RoboJet X-Style Issue 16 support

RC24 recognizes the exact app/navigation pair on the shared overlay kernel23 base,
using a strict component profile. Unknown or mixed pairs fall back to SSH-only.
The service also checks the complete running pair. In the initial RC24 trial,
both web and CLI rejected motion and settings mutations while the telemetry
contract was reviewed. Current source inherits the shared basic-control policy
and uses `--legacy-spatial` for this pair. Availability of basic controls does
not establish successful execution on X-Style; saved-map support is read-only.

The app exports get_system_info at 0x17644, copying 92 bytes from 0x45964.
recv_packet at 0x177a2 constructs the cache: state +0, fan +4, water +8,
battery +12, continue +16, YMop +20, DND +24, ridge +28, cliff +32,
area +36, time +40, error +44. Initialization is at 0x45e24; the volume
getter at 0x1a264 reads 0x45a8a. Reads require initialization, two identical
copies and bounds checks. Cache read time is not measurement freshness.
Area and time remain raw counters; physical units are not established.

Navigation is recognized by hash only. No other variant's RAM addresses are reused.
The native startup selects ydlidar_s3k. Numeric source calibrations are preserved;
the installer accepts only the reviewed startup template after normalizing the
explicitly supported calibration fields. No native executable is distributed.

Validation: synthetic cache and invalid-state regressions, strict installer catalog
checks, and independent clean-image QEMU boot. See private lab evidence for the
installation and live RC24 results. This is not a physical-hardware validation or
a complete release matrix run.

RC24 Full installation and local-mode acceptance also passed in the independent
QEMU guest: authenticated assets/status, exact deployed hashes and mutation guards.
The RC24 saved-map decoder did not recognize native MAP_20.
No cold boot after Full installation or physical test has been performed.

## Post-RC24 development: saved relo4 and native map reference

Maps V1.20 adds strictly read-only relo4 decoding:156-byte header, whole-file
checksum with field152 zeroed, six bounded length-prefixed blocks, GRID v2 with
LZ4 occupancy. The three trailing relocation payloads remain opaque. The ordinary
parser and restore profiles reject version4. Synthetic malformed-input regressions
and the private original MAP_20 (240x320 at5cm) pass. No native file is rewritten.

Observer V1.27 reads only the published MultipleMap employer reference, traced
from0x9aad4 through singleton0x9a970/getter0x1478f4: guard0x6299e8, object0x6299ec,
ID+0x44. Exact hash, repeated reads and range/guard checks; no inferred pose,
relocalization, current-file match or raster alignment. Original QEMU reports20.

Native type1 commands at0x70e0c use RPC404f/4050 and polling0x6b760. The existing
QEMU appctl_msg thread waits with a pending4050 and four queued messages, observed
without sending commands. Finite captured MCU input does not validate response
completion. Completing basic-control validation requires MCU response and
state-transition checks on hardware or a suitable simulation; geometric controls
additionally need pose/coordinate and zone contracts. Telemetry-only guards
remained enabled in this recorded QEMU trial; the later shared source policy
has not been validated in that guest.

These two components were deployed as a development override only in X-Style QEMU,
with a backup and updated hash manifest. Native processes/boot/agent and other
QEMU sessions were preserved. RC24 archives remain unchanged; no physical tests.
