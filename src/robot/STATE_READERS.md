# Current-state normalization

The observer normalizes every supported app-server firmware into the same
`working_status` vocabulary. Native codes 4 and 70 mean `Hibernating` and
`CleanDone`; codes 11/12 mean `AutoClean`. UI and agent state policies consume
these names rather than firmware addresses.

## Exact executable profiles

`src/zigma_app_profile.h` selects each layout by executable SHA-256. Several
hardware/installer variants share the same app executable and therefore reader.

| App profile | General status address | Current-state address | Selected source |
| --- | --- | --- | --- |
| zigma | `0x48e24` | `0x48eac` | `robot_work_state` |
| puron | `0x48980` | `0x48a04` | `robot_work_state` |
| zigma-issue04 | `0x49c44` | `0x49ccc` | `robot_work_state` |
| robojet-issue08 | `0x4395c` | `0x4395c` | General cache, first word |
| okami-issue15 | `0x3c7c4` | `0x3c7c4` | General cache, first word |
| robojet-x-style-issue16 | `0x45964` | `0x459e4` | `robot_work_state` |

In the Zigma and Issue04 receive routines, the incoming state is saved to
`robot_work_state` before a condition can substitute 70 into the general status
block. Their general cache can therefore report `CleanDone` while the received
state says something else. Puron and X-Style also export and populate a separate
`robot_work_state`. The reviewed RoboJet and OKAMI15 receive paths preserve the
incoming state in their general cache; no alternate address is assumed.

`cached_app_status()` contains the reader selection, including Puron's distinct
cache layout, followed by common state normalization. The profile table holds
address differences; command consumers do not need to know those addresses.

## Validity and timestamps

The selected state requires an initialized native cache and two matching reads.
Invalid, changing or unreadable state becomes `unknown`, with a null
`working_state_code`. An unreadable known-profile status block cannot leave a
historical log state presented as the current state.

`vendor_state_code` preserves the general cache value. `working_state_code` and
`working_status_source` identify the selected operational state. A disagreement
clears `observed_at`; reading memory does not create a new measurement timestamp.
Delayed core IPC reports cannot replace a conflicting native state.

This is the latest state retained by the native receiver, not proof of the
robot's instantaneous physical state. A stalled producer can retain old values.
Existing independent communication and age checks still apply. Static firmware
analysis and synthetic tests do not establish physical command compatibility.

## Regression checks

Run `make test-app-profiles` in this directory for all six cache layouts,
normalization, conflicting status sources, initialization/read failures, changing
reads, timestamp preservation and delayed IPC conflicts. The profile-specific
Puron, RoboJet, OKAMI15 and X-Style tests cover their remaining cache fields.
`test-geometry-dispatch` checks the common agent behavior separately.
