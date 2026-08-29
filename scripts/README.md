# Repository entry points

- `run_v1.py`: forwards to the frozen V1 runner.
- `run_v2.py`: forwards V2 CLI arguments or runs the professional default pipeline.
- `compare_v1_v2.py`: forwards to the independent comparator.
- `run_all.py`: verifies/reuses the single immutable V1 evidence run, creates a new V2 run, executes comparison and prints the three evidence paths.

Every script returns non-zero on a material failure. None masks results, deletes old evidence or writes to an external system.
