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


## Offline spatial contracts recovered after RC24

Static inspection of the exact native pair identifies the CommVSLAM map cache
at `0x61e780 + 0x5a4`, initialized through guard `0x61e774`. Getter `0x6ca6c`
and setter `0x6cbb4` agree on raster vector +24, origin +44/+48, dimensions
+52/+56 and resolution +60 relative to that cache. The getter consumes the
update flag at object+0x5e8: this flag is not persistent map validity and must
not be cleared by a passive reader. This layout is implemented by the development reader described below.

The native sender snapshots trajectory/types at `0x629328` and three pose
words at `0x629340`; typed message4 writer `0x52a08` emits a 16-byte envelope,
12-byte pose and 12-byte point records. Producer freshness and the meaning of
all pose words still require tracing. App cleaning-trajectory conversion swaps
and negates both axes; navigation-route conversion keeps axes and negates Y.
They must not share an assumed transform to the displayed raster.

A separate relocation pose getter at `0x9b28c` reads object `0x61b770`, requires
byte +0x56a and returns X/Y (+0x56c/+0x570) and wrapped heading (+0x574 plus
correction +0x580). The calculation path writes that gate and logs those fields.
The separate `m_valid_info` byte is +0x569. This does not establish alignment to
MAP_20 or measurement freshness; no direct getter call site was identified.

The app parses existing `goto_point` JSON as two numeric integer fields,
converts them to floats, negates Y and constructs group2/opcode0x20. Native
parsers also exist for planning rectangles, forbidden zones, room selection,
split/merge and room policies. Native parser support does not establish the
UI coordinate contract, readback correctness or physical arrival.

These findings were checked against the exact binary hashes and 23 static
hash/instruction/constant assertions. No native binaries or private maps are
included here. No runtime changes, installation or physical tests were performed.
Next work is the passive adapter, frame/geometry integration and subsequent
hardware validation. MCU response emulation is not a prerequisite.


## Development integration: observer V1.33 / agent V1.54

The exact-hash passive reader now publishes the active raster and cleaning
trajectory. It validates repeated snapshots, vectors, dimensions and finite
metadata, preserves fractional origins in native tenths, and does not consume
update flags. A missing native map remains unavailable; no saved-map fallback.
The agent preserves this source and checks snapshot age and native identity.

Trajectory alignment is limited to the demonstrated 5-cm raster: the native
app uses 20 cells/metre. Other raster resolutions omit the aligned trajectory.
No active-map position marker or heading is inferred from the untraced publisher
word. Relocation pose is separately exposed under
`native_map_reference.relocation`, with validity flags, unknown measurement time
and `native_relocation` frame; saved/active map alignment remains unproven.

CLI V1.40 and zones V1.11 share X-Style resolution-to-control-grid scaling.
The native rectangle receiver loads 0.05 at `0x70a04` from `0x70cd8`.
Basic controls remain available under the existing shared policy. Successful
arrival, correct physical zone placement and zone readback are not established.

Offline sparse-memory, invalid-input, API expiry/identity, navigation and Issue15
regressions pass; the new reader passes AddressSanitizer/UBSan. Four ARM components
compile. No robot/QEMU deployment, new installer RC or physical validation has
been performed. Remaining development includes tracing the map-pose producer,
zone readback integration and the opaque relo4 restoration payloads.


## RC25b hardware-trial package

RC25b includes observer V1.33, agent V1.54, CLI V1.40 and zones V1.11 above.
The Issue16 component profile additionally accepts one exact reviewed S51hoslam
hash for the private Ciccia Camsense/calibration adaptation. The original
numeric-calibration template remains unchanged; no alternative hardware model
is accepted through that template. Native binaries/base/module checks remain
strict. No vendor image or private configuration is distributed in RC25b.

All 156 installer tests pass, including acceptance of the exact adapted startup
and rejection of missing/mismatched components; X-Style, navigation and API
regressions pass. ZIP and tar.gz contain identical files and all manifest hashes
verify. Package creation is not installer acceptance or navigation validation
on physical hardware; the owner performs the subsequent installation.
