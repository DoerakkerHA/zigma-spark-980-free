# Issue15 active navigation map

Observer V1.28 and agent V1.48 expose the active navigation raster, recorded
trajectory and native publisher's cached pose through the existing main-map UI.
This is a passive adapter for navigation SHA256
`7c9cbd01f1f115252ac5af002e7e17c8fcff745a3d43fe20a7dbc124f6672bc7` only.
It does not require changes to the MCU firmware or native binaries.

## Audited native contract

The ARM disassembly provides the following independent producer/consumer pairs:

- `CommVSLAM::GetMap` at `0x209a60` copies the 68-byte MapOutput at
  `0x718fa0 + 0x5a4`. Singleton initialization guard: `0x718f90`.
- `MapAppserverWriter::WriteMap` at `0x1ee948` publishes the third vector
  (MapOutput +24), dock +36/+40, origin +44/+48, width/height +52/+56,
  and resolution +60. The raster is one byte per cell, not packed bits.
- App handler `0x1b574` converts values below 120 to cell 1, 120–129 to 3,
  and 130 or above to 0. Its origin is `[trunc(ox), trunc(height - oy)]`.
- `MapSenderThread` at `0x1d9d14` copies the trajectory vector at `0x71880c`,
  point-type vector at `0x718818`, and three published pose floats at `0x718824`.
  It passes these to `WriteTrajectoryIncludeType` at `0x1eece8` (vtable +24).
- The producer at `0x1cf532` rebuilds the two vectors from trajectory nodes.
  At `0x1cf612..0x1cf692`, it writes the published pose from CommVSLAM
  +0x858/+0x85c/+0x860, converting it to `(y, -x, wrap(theta - pi/2))`.
  The reader uses the already-converted publisher fields, not MCU odometry.
- App path handler `0x1c650` projects world points into the same raster frame:
  `grid_x = origin_x - world_y / resolution`,
  `grid_y = origin_y - world_x / resolution`.
  The corresponding heading is `atan2(-cos(theta), -sin(theta))`.
  The planner's separate integer transform has a one-cell offset and is not
  used for this app frame.

## Semantics and limitations

All reads use O_RDONLY. The adapter reads metadata and buffers twice, checks
bounds, lengths, initialization and process generation, and rejects mismatches.
It never takes native locks, consumes updated flags, reads message queues,
requests a map, or sends movement commands. Double reads detect observed
changes; they cannot provide a native mutex-protected atomic transaction.

A nonempty, valid trajectory is required before exposing the associated
published pose. Invalid trajectory/pose data does not suppress a valid raster.
An absent raster produces `active_map_unavailable`; saved MAP files are never
used as an active-map fallback. No raster or trajectory is retained across
failed reads. Native point types are preserved without assigning unsupported
cleaning semantics. Planned paths are not merged into recorded trajectories.

`live:false`, `freshness:unknown` and `measured_at:null` are intentional:
reading a cache now does not establish a new sensor measurement. Position is
labelled cached by the UI. The map frame identifier combines native process
start time and geometry; it is not a saved-file ID or a durable map identity.
The saved-file ID remains null. The independent Relocation reference stays
separate and does not establish saved-map alignment.

The API rejects snapshots older than 15 monotonic seconds, mismatched process
identity, and old generic SHM documents in this firmware mode. ETag caching
also expires so a stopped observer cannot leave a successful 304 indefinitely.
Saved maps remain a separate view; map editing and movement support are not
extended by this read adapter.

## Validation

`make test-issue15-active` tests an asymmetric raster, all occupancy thresholds,
noninteger origins, swapped axes, heading, point types, absent/invalid pose,
NaN coordinates, invalid vector bounds, resolution, dimensions, truncation and
wrong executable profile/initialization. It operates on a temporary sparse
file, never another process's memory. The ARM build of this test and the
existing Issue15, navigation-profile and API guard tests run in the existing
QEMU guest. The actual idle QEMU firmware has no populated active raster;
that observation validates the unavailable response, not a real cleaning map.
Physical trajectory alignment during a real run remains unverified.

On 2026-11-29 these components were also installed on physical Ciccia after
explicitly switching validation to hardware. Authenticated map/status/assets,
installed hashes and unchanged native process/boot identities passed. The
native singleton was initialized but its width, height, raster vector and
trajectory vector were all zero. Therefore the hardware API correctly returns
`active_map_unavailable` and no pose. No motion or MCU update was requested;
real generated-map alignment remains pending. QEMU sessions were left open.

The later reference-selection adapter can display a saved map in Detailed view
when its header uniquely matches the cached logical reference. This does not
set saved_map_aligned or overlay the active pose on that saved raster. The
measurement-time audit in ISSUE15-INTEGRATION.md traces the fused-pose producer;
there is still no verified measurement timestamp for the published cache.
