# Freshness policy

The bundled source is a deterministic synthetic fixture, so it has no genuine upstream arrival time and must not be described as live telemetry. A successful local run proves reproducibility, not operational freshness.

For a future governed source, record the upstream event watermark, extraction time, permitted delay, latest successful publication and evidence age. The proposed warning threshold is 24 hours, but it becomes enforceable only after the business owner approves an actual delivery schedule. Until then, freshness monitoring is `DEFERRED` and contributes neither a pass nor a failure to release scoring.
