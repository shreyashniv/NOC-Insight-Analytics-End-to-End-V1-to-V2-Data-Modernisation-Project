# Power BI validation entry point

The complete procedure is `tests/refresh-and-test-guide.md`. A valid release runs every required clean-refresh, model, KPI/group reconciliation, visual interaction, accessibility, performance, security, portability, and evidence test there.

The report remains `STATIC_BUILD_SPECIFICATION` while the PBIX is absent. A screenshot or typed PASS cannot change that status. The evidence set must bind one PBIX SHA-256 and Desktop version to one successful `v2_run_id`, source hash, parameter selection, refresh result, exact catalogues, exported DAX values, and independent reconciliation.
