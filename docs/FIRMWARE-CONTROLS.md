# Firmware controls and legacy spatial decoding

Firmware compatibility alone does not disable web or CLI commands. Command dispatch remains available while native completion and physical behavior are being validated. A queued command is not proof that the robot completed the requested action.

The agent's `--legacy-spatial true` option selects the legacy map/reference decoder independently of command availability. The old `--telemetry-only` argument remains a compatibility alias for that decoder; it no longer prohibits commands. Status exposes `legacy_spatial` and reports `telemetry_only: false` for older clients.

Start, pause and dock stay available regardless of cached activity. Busy/disconnected states, authentication, input validation and operation-specific format requirements still apply. Unknown spatial data remains unavailable rather than being replaced with a saved map or fabricated position.

Regression coverage includes mocked clean/fan dispatch, legacy reference expiry and web controls across cached activity states. Physical command completion must be validated separately.
