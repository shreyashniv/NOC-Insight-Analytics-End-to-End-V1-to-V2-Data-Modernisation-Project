# Runtime data boundary

The only committed active input is under root `shared/data/`. V2 does not keep a duplicate raw authority. Successful pipeline outputs live in immutable root `artifacts/runs/v2/<run_id>/data/`; failed records live only in that run’s quarantine. Local ad-hoc data under this folder is ignored and must never be treated as committed evidence.
