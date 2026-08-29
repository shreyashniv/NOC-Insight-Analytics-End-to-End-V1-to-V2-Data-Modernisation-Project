# Governed analytical workspace

Reusable rules live in `src/noc_insight`, not in notebooks. The notebook is a thin consumer of a selected successful run and must never contain credentials, personal paths, database writes or a second formula implementation. Durable findings belong in versioned reports linked to a run/comparison ID.
