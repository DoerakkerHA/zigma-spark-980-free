# Issue15 client integration

This development work targets the client's exact Issue15 firmware. A different MCU on Ciccia is not a compatibility verdict for that hardware. No MCU workaround or replacement is part of this work.

## Telemetry

The app's 88-byte cache contains unsigned counters at +32/+36, read without scaling from 16-bit packet fields at +33/+35 (recv_packet 0x16106..0x16110). Its history and status serializers forward them unchanged as CleanArea/CleanTime (0x1bf1c..0x1bf38 and 0x1c34c..0x1c360).

**Units established by the exact native cloud client:** CleanTime is minutes and CleanArea is square metres. In ygclient (SHA256 ce73b4c04b012c7ea57d0e46b8bacd20ab4110596093205fa62cce86b5c77d39), IotClient::mHandleUploadCleanRecord loads CleanTime, loads constant 60 at 0x6faa4, and multiplies at 0x6fabc. At 0x6fafe it passes that integer to mInsertUpload; that function preserves it in r9 (0x6eee8) and writes it under the explicit key clean_time_s (literal 0xdeda3, use 0x6f51c..0x6f54a). CleanArea is passed without a scale conversion (0x6fab0..0x6fab8, 0x6fafa) and serialized under clean_area_m2 (literal 0xdedb0, use 0x6f560..0x6f58a). Area string formatting can truncate decimal places in the uploader, but does not introduce a unit scale.

Therefore the required normalization is clean_time_s = CleanTime * 60 and clean_area_m2 = CleanArea. This establishes the vendor protocol units without requiring robot motion or MCU modification; it does not establish timestamp freshness or physical measurement accuracy. Observer V1.31 applies this normalization only to the exact Issue15 profile, retains raw counters and labels statistics_units_source as issue15_native_history_contract. Cache/core receipt agreement continues to compare raw counters; unit normalization does not make a cached reading fresh. Zero and the full uint16 range are supported.

The core now preserves raw counters and marks whether an individual incoming status message contains all required valid fields. Observer compares raw counters with the exact legacy cache, avoiding false mismatches against null converted statistics. It preserves unverified units during merging. The API separately exposes status_report_recent/status_report_age_s using monotonic receipt time, complete-report evidence and receiver/cache agreement. Receipt is not a sensor measurement timestamp. The web explains this distinction and exposes the raw counters in statistics tooltips.

## Editing

Issue15's native app uses a split wall/polygon cache at 0x3cbd4: configuration received flag +4, wall pointer +16, polygon pointer +20. recv_packet at 0x1647c and wifi_app_msg_send_map_config at 0x1c448 agree on count+16*n walls and count+32*n polygons. Both sets are read twice; uninitialized or inconsistent data is not presented as an empty map.

The polygon JSON contract is forbidden_zone_x/forbidden_zone_y. Parser 0x1abfe checks those keys, negates Y at 0x1ad22 and sends native type6 at 0x1aca4. The adapter uses this exact branch and paired navigation hash. Only unclassified no-clean/no-mop polygons are supported by that format; separate mop/vacuum classes are not encoded. Virtual walls now use laser_wall_line_x/laser_wall_line_y: parser 0x1aedc..0x1af7e reads endpoint pairs and negates Y; native type5 is dispatched at 0x1a73a. The web supports creation, moving, endpoint editing and deletion, including horizontal, vertical and negative-slope lines. Each update sends the complete wall and polygon sets, with explicit empty wall arrays for deletion. The canonical helper also supports omitted wall keys for preservation. Up to 12 walls and 12 polygons are encoded independently; readback order matches the native wall-first publication.

## Saved maps

The existing library now accepts validated legacy formats for byte-preserving copies, preview, local naming and library trash management. Synthetic relo0/relo1 fixtures verify copied bytes exactly. Native robot files are not rewritten by library operations. For relo1, header +20 is the native reference ID; the filename remains a separate slot. Navigation parse_from_file at 0x234952 loads that field into Relocation+0x294. The catalog exposes native_reference_id and a unique reference_file_slot match separately, without claiming active-raster alignment. relo0 does not establish a reference ID from its checksum field.

The exact Issue15 app/navigation pair now supports restoring a protected relo1 copy. App dispatch table entry 0x20488 selects type9 handler 0x1a108; HisMapId/HisFilePath lead to native type24. Navigation setCurrentMapFromFile at 0x239d38 verifies the parsed reference against the requested ID (0x239e7e..0x239e88). A nonzero header ID is sent even when the source filename is MAP_0. The legacy checksum excludes the final four bytes. Import backs up every MAP_<slot> before dispatch because the native import handler clears the local catalog; unreadable or changed files abort dispatch, and partial protected backups are retained. The generated archive contains only hoslam_map.

Native success and the matching reference terminate restoration as native_restored. This does not assert raster alignment or start cleaning. Existing modern formats retain their stricter publication checks. Individual native deletion remains unimplemented: the modern del_local_map contract is absent. Agent V1.52/maps V1.23 add a separate Clear all robot maps action, POST /api/maps/clear-all and clear-all-native helper. It sends the native app WorkStatus=ClearMap with explicit catalog-wide scope, never a single-slot deletion. Backups default to all readable native MAP files; users can explicitly opt out. The inventory is checked before/after backup, the exact app/navigation identity and queue receiver are checked before dispatch, and changes/unreadable files abort dispatch. The response is dispatched, not completion; an empty catalog with reference zero is reported separately as catalog_empty_observed. Existing protected library copies remain untouched. Library trash/purge operations remain available; they affect protected copies only.

## Spatial commands

Native app goto_point parsing at 0x1a87e converts integer X and negated Y to floats and emits command0x20. Existing PlanningRect and goto command routes are reused. Navigation receiver 0x219dbe loads 0.05 from 0x21a090, establishing a 5-cm control unit independently of raster resolution. Agent converts raster-relative destinations, rectangles and polygons into these units; observer converts cached zones back; CLI bounds/arrival checks convert native targets into raster coordinates. Nonrepresentable integer coordinates are reported, not silently rounded. Readers accept the same 4-MiB map bound as the active-map API.

Area and goto now retain explicit feedback. Area start requires a post-dispatch complete report of PlanningRect; a subsequent CleanDone is completion_reported, while returning to idle is ended_unconfirmed. Timeout never silently marks an area complete. Goto compares the requested map frame and destination against a changed pose; a cache match is target_cache_observed, not arrival. arrival_observed additionally requires a fresh live measurement timestamp. Boot changes, errors, missing reports and timeouts remain explicit. These observations are not command-ID acknowledgements: the protocol does not carry a request ID.

## Validation and remaining work

Host tests use synthetic memory/files and mocked IPC, never robot movement. Tests cover counter agreement/conflict/generation, configuration initialization, signed geometry, preservation of wall keys, byte-identical legacy copies, control-grid scaling and existing navigation/map regressions. ARM builds are checked separately. These changes have not been deployed to a robot or validated on client hardware.

Remaining: the Issue15 native individual-delete adapter and physical verification of Clear all; hardware validation of wall readback, native import, command outcomes and map alignment. Current pose caches have no measurement timestamps, so physical arrival is deliberately not asserted from them. No MCU investigation is required. Development components: agent V1.53, observer V1.32, zones V1.10, maps V1.23. No deployment or QEMU testing was performed for this increment.

## Reference selection and measurement-time audit

The Detailed view now selects the unique saved slot matching the native reference, including MAP_0/reference12 among multiple saved maps. It verifies the preview header reference and discards a result if the active frame/reference changes during the fetch. Ambiguous or unmatched references are not silently selected. This is saved-file selection, not spatial registration; position/path overlays remain in their own demonstrated frame.

The binary audit traces the published fused pose to CommVSLAM::on_float_async channel2 (0x20d25e): float payload +24/+28/+32 is copied to singleton +0x858/+0x85c/+0x860 at 0x20d38e..0x20d39a. Main publishes those fields through the existing axis/heading transform at 0x1cf612 onward. That copy does not store a measurement timestamp with the pose. OnLocalSlamResult accepts a Cartographer time, but its correspondence to this independently received fused pose has not been established. No timestamp from that callback is assigned to the cached pose; live=false and measured_at=null remain correct.

RestoreInfo applies the saved Grid2D to an existing submap through UpdateFromGridProto (0x238faa). Matching the reference alone does not determine that submap's pose-graph transform into the active raster. Automatic saved/active raster registration remains unimplemented; the transform formula is now established, but its association with the restored file and its generation/lifetime remain unproven. Neither limitation requires changing the MCU firmware, and neither is claimed solved by synthetic tests.

## Optional fused-message progress (observer V1.32 / agent V1.53)

The exact Issue15 navigation binary has an optional diagnostic high watermark. OnFlatRpcRequestCallback passes message +12 to on_float_async (0x21a8a6..0x21a8c0). Channel 2 calls ADebugHelper::SendFloats before copying the fused pose. SendFloats updates its +0xc0 field only when this unsigned value increases (0x26be4c..0x26be58). The guarded singleton is at 0x77dec8, its initialization guard at 0x77dfc0 and watermark at 0x77df88. The raw value's units are unknown; it is not labelled a sensor timestamp or packet count.

The observer passively reads this optional watermark only for the exact binary hash and an initialized singleton, using repeated reads and process-generation checks. It never enables native diagnostics. API status may include native_pose_reports with raw_watermark, advance_observed, progress_recent and the monotonic observation window. The first sample establishes a baseline. A process change, decreasing value or invalid read resets it. A detected increase is recent only if the entire observation window is within 15 seconds; long sampling gaps cannot manufacture freshness. The agent recalculates age at request time and removes expired snapshots or mismatched native processes. The metadata is omitted from map.json.

This indicates progress of the native debug watermark when available. Debug may be disabled, and native high-watermark handling suppresses decreases/wraparound; lack of progress does not establish lack of messages. Because the watermark is updated before the fused-pose cache, it does not timestamp the displayed pose. pose_measurement_time_known=false, live=false and measured_at=null remain unchanged. Command availability is unchanged.

## Proven transform and outstanding binding

PoseGraph2D::GetLocalToGlobalTransform (0x2f2d90) calls ComputeLocalToGlobalTransform (0x2f2bc4). For an existing optimized submap the latter computes:

    T_global_from_local = T_global_submap * inverse(T_local_submap)

The global pose lookup/Embed3D is at 0x2f2c5e/0x2f2c66; local inverse and multiplication are at 0x2f2d2e/0x2f2d38. RestoreInfo chooses an existing submap and replaces its Grid2D (0x238faa). DrawBitmap paints global submap slices and swaps raster axes; the existing active-grid projection is grid_x = origin_x - world_y/resolution, grid_y = origin_y - world_x/resolution.

An offline model tests asymmetric landmarks, translation, positive/negative rotation, inverse transforms, active-raster axes and invalidation on reference/process/restore/submap/graph changes. These synthetic identities specify a proposed binding contract; they are not native fields already exposed by the observer. Full saved-grid pixel registration still requires proof of the saved-file-to-submap binding, its lifetime, and saved-grid cropping/origin conversion. Choosing whichever submap is last later is not sufficient. The model is private research evidence, not a production overlay adapter.

Validation for this increment: five host C suites (active raster/progress, map reset/expiry, Issue15 profile, X-Style profile, spatial feedback), six offline geometry tests and ARM observer/agent builds passed. No deployment, robot, UART, QEMU or MCU operations.
