# Screenshot evidence

This directory keeps two deliberately separate evidence classes. The distinction prevents a polished design preview from being mistaken for a Power BI deliverable.

## Premium HTML control-room gallery — available

The [eight-screen decision gallery](html_reference/page_index.md) contains browser captures from the repository's verified, self-contained HTML analytical dashboard. Together, the screens form a reviewer tour from executive portfolio health through operational distributions, SLA performance, risk logic, data quality, V1-to-V2 comparison and source lineage. The release uses genuine analytical graphics—including donuts, heat matrices, an impact/risk scatter, an SLA double ring and ratio strip, a DQ radial, and a segmented parity bar—chosen for the question being answered.

The gallery is bound to:

- V2 run `v2-release-20260819-008`;
- comparison `cmp-b0628ba8e08ebee1`; and
- 32 governed synthetic ticket records.

The authoritative [visual manifest](html_reference/visual_manifest.csv) records the page ID, filename, source dashboard, capture time, dimensions, SHA-256 and the explicit `power_bi_claim=false` boundary for every image.

These captures are useful as:

- a first-sight executive and reviewer tour;
- evidence of the executable HTML dashboard's decision design;
- a Power BI page-design preview and visual acceptance baseline; and
- presentation material for this governed synthetic demonstration.

They are **not** Power BI Desktop screenshots, PBIX refresh evidence, Power BI Service evidence, proof of a production connection, or proof of real-time monitoring.

## Genuine Power BI screenshots — absent

No real PBIX has yet passed the documented build and refresh tests. After that verification, capture one current, readable Power BI screenshot per page. Each filename must begin with the page ID, and a separate Power BI evidence manifest must record the PBIX SHA-256, report version, `v2_run_id`, source SHA-256, refresh UTC, page ID/title, screenshot SHA-256, capture tool and reviewer.

Power BI screenshots are presentation evidence only. They never replace the PBIX, refresh result, model/page/visual/measure inventories, exported DAX values or reconciliation report. Do not reuse screenshots from the audited source repository as if they came from this reconstructed data basis.
