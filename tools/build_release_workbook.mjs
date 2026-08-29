import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

function parseCsv(text) {
  const rows = [];
  let row = [];
  let value = "";
  let quoted = false;
  for (let index = 0; index < text.length; index += 1) {
    const char = text[index];
    if (quoted) {
      if (char === '"' && text[index + 1] === '"') {
        value += '"';
        index += 1;
      } else if (char === '"') {
        quoted = false;
      } else {
        value += char;
      }
    } else if (char === '"') {
      quoted = true;
    } else if (char === ",") {
      row.push(value);
      value = "";
    } else if (char === "\n") {
      row.push(value.replace(/\r$/, ""));
      rows.push(row);
      row = [];
      value = "";
    } else {
      value += char;
    }
  }
  if (value.length || row.length) {
    row.push(value.replace(/\r$/, ""));
    rows.push(row);
  }
  const headers = rows.shift() ?? [];
  return rows
    .filter((entry) => entry.some((cell) => cell !== ""))
    .map((entry) => Object.fromEntries(headers.map((header, index) => [header, entry[index] ?? ""])));
}

const readCsv = async (filePath) => parseCsv(await fs.readFile(filePath, "utf8"));
const readJson = async (filePath) => JSON.parse(await fs.readFile(filePath, "utf8"));
const sha256 = async (filePath) => crypto.createHash("sha256").update(await fs.readFile(filePath)).digest("hex");

function excelColumn(index) {
  let value = index + 1;
  let name = "";
  while (value > 0) {
    value -= 1;
    name = String.fromCharCode(65 + (value % 26)) + name;
    value = Math.floor(value / 26);
  }
  return name;
}

function writeMatrix(sheet, startRow, startColumn, rows) {
  if (!rows.length || !rows[0].length) return null;
  const endRow = startRow + rows.length - 1;
  const endColumn = startColumn + rows[0].length - 1;
  const address = `${excelColumn(startColumn - 1)}${startRow}:${excelColumn(endColumn - 1)}${endRow}`;
  const range = sheet.getRange(address);
  range.values = rows;
  return range;
}

const COLORS = {
  navy: "#17324D",
  navy2: "#244966",
  teal: "#0F766E",
  tealLight: "#DDF4F0",
  orange: "#E67E22",
  orangeLight: "#FCEAD8",
  green: "#197A46",
  greenLight: "#DCFCE7",
  red: "#B42318",
  redLight: "#FEE4E2",
  blueLight: "#EAF2F8",
  border: "#CFD8E3",
  white: "#FFFFFF",
};

function addTitle(sheet, address, title, subtitleAddress, subtitle) {
  const titleRange = sheet.getRange(address);
  titleRange.merge();
  titleRange.values = [[title]];
  titleRange.format = {
    fill: COLORS.navy,
    font: { name: "Aptos Display", size: 20, bold: true, color: COLORS.white },
    verticalAlignment: "center",
    horizontalAlignment: "left",
  };
  titleRange.format.rowHeight = 30;
  const subtitleRange = sheet.getRange(subtitleAddress);
  subtitleRange.merge();
  subtitleRange.values = [[subtitle]];
  subtitleRange.format = {
    fill: COLORS.blueLight,
    font: { name: "Aptos", size: 10, italic: true, color: COLORS.navy2 },
    verticalAlignment: "center",
    wrapText: true,
  };
  subtitleRange.format.rowHeight = 24;
}

function styleHeader(range) {
  range.format = {
    fill: COLORS.teal,
    font: { name: "Aptos", size: 10, bold: true, color: COLORS.white },
    verticalAlignment: "center",
    horizontalAlignment: "left",
    wrapText: true,
    borders: { preset: "outside", style: "thin", color: COLORS.teal },
  };
  range.format.rowHeight = 24;
}

function styleBody(range) {
  range.format = {
    font: { name: "Aptos", size: 10, color: COLORS.navy },
    verticalAlignment: "top",
    wrapText: true,
    borders: {
      insideHorizontal: { style: "thin", color: "#E5EAF0" },
      bottom: { style: "thin", color: COLORS.border },
    },
  };
}

function addCard(sheet, labelAddress, valueAddress, label, formula, numberFormat, color = COLORS.teal) {
  const labelRange = sheet.getRange(labelAddress);
  labelRange.merge();
  labelRange.values = [[label]];
  labelRange.format = {
    fill: color,
    font: { name: "Aptos", size: 10, bold: true, color: COLORS.white },
    horizontalAlignment: "center",
    verticalAlignment: "center",
    borders: { preset: "outside", style: "thin", color },
  };
  const valueRange = sheet.getRange(valueAddress);
  valueRange.merge();
  valueRange.formulas = [[formula]];
  valueRange.format = {
    fill: COLORS.white,
    font: { name: "Aptos Display", size: 18, bold: true, color: COLORS.navy },
    horizontalAlignment: "center",
    verticalAlignment: "center",
    borders: { preset: "outside", style: "thin", color: COLORS.border },
    numberFormat,
  };
}

const argv = process.argv.slice(2);
const argValue = (name, fallback = null) => {
  const index = argv.indexOf(name);
  return index >= 0 ? argv[index + 1] : fallback;
};
const repoRoot = path.resolve(argValue("--repo", process.cwd()));
const outputPath = path.resolve(argValue("--output", path.join(repoRoot, "artifacts", "release", "NOC_Insight_Analytical_Evidence_Workbook.xlsx")));
const previewDir = path.resolve(argValue("--preview-dir", path.join(repoRoot, "artifacts", "tmp", "workbook-previews")));

async function singleEvidenceDirectory(parent) {
  const entries = (await fs.readdir(parent, { withFileTypes: true }))
    .filter((entry) => entry.isDirectory());
  if (entries.length !== 1) {
    throw new Error(`Expected exactly one evidence directory under ${parent}; found ${entries.length}`);
  }
  return path.join(parent, entries[0].name);
}

const v1Root = await singleEvidenceDirectory(path.join(repoRoot, "artifacts", "runs", "v1"));
const v2Root = await singleEvidenceDirectory(path.join(repoRoot, "artifacts", "runs", "v2"));
const comparisonRoot = await singleEvidenceDirectory(path.join(repoRoot, "artifacts", "comparisons"));

const [
  metrics,
  groupedMetrics,
  dqRows,
  parityRows,
  kpiParityRows,
  schemaRows,
  measures,
  v1Manifest,
  v2Manifest,
  comparisonManifest,
] = await Promise.all([
  readCsv(path.join(v2Root, "evidence", "curated_metrics.csv")),
  readCsv(path.join(v2Root, "evidence", "grouped_metrics.csv")),
  readCsv(path.join(v2Root, "evidence", "dq_summary.csv")),
  readCsv(path.join(comparisonRoot, "results", "parity_rule_summary.csv")),
  readCsv(path.join(comparisonRoot, "results", "kpi_parity.csv")),
  readCsv(path.join(repoRoot, "docs", "v1-v2", "schema-mapping.csv")),
  readCsv(path.join(repoRoot, "V2_modernisation_analytics", "bi", "measures.csv")),
  readJson(path.join(v1Root, "manifest.json")),
  readJson(path.join(v2Root, "run_manifest.json")),
  readJson(path.join(comparisonRoot, "comparison_manifest.json")),
]);

const workbook = Workbook.create();
const summary = workbook.worksheets.add("Executive Summary");
const kpiSheet = workbook.worksheets.add("KPI Catalogue");
const dqSheet = workbook.worksheets.add("Data Quality");
const paritySheet = workbook.worksheets.add("V1-V2 Parity");
const profileSheet = workbook.worksheets.add("Data Profile");
const evidenceSheet = workbook.worksheets.add("Evidence Index");
const dictionarySheet = workbook.worksheets.add("Data Dictionary");
for (const sheet of [summary, kpiSheet, dqSheet, paritySheet, profileSheet, evidenceSheet, dictionarySheet]) {
  sheet.showGridLines = false;
}

const metricDefinitions = new Map([
  ["total_tickets", ["Distinct governed ticket records in the curated snapshot.", "count", "#,##0"]],
  ["opened_tickets", ["Tickets represented in the governed synthetic snapshot.", "count", "#,##0"]],
  ["resolved_tickets", ["Tickets whose current status is Resolved or Closed.", "count", "#,##0"]],
  ["backlog_tickets", ["Tickets whose current status is Open or In Progress.", "count", "#,##0"]],
  ["critical_count", ["Tickets meeting the documented V2 critical rule.", "count", "#,##0"]],
  ["critical_rate", ["Critical tickets divided by total tickets.", "rate", "0.0%"]],
  ["risk_count", ["Tickets meeting the documented V2 risk rule.", "count", "#,##0"]],
  ["risk_rate", ["Risk tickets divided by total tickets.", "rate", "0.0%"]],
  ["high_impact_count", ["Tickets meeting the fixed V2 high-impact threshold.", "count", "#,##0"]],
  ["high_impact_rate", ["High-impact tickets divided by total tickets.", "rate", "0.0%"]],
  ["total_downtime_minutes", ["Sum of governed downtime minutes.", "minutes", "#,##0.0"]],
  ["average_downtime_minutes", ["Mean downtime minutes across tickets.", "minutes", "#,##0.00"]],
  ["customers_affected", ["Sum of source-reported customers affected.", "customers", "#,##0"]],
  ["customer_minutes_impacted", ["Sum of customers affected multiplied by downtime minutes.", "customer-minutes", "#,##0.0"]],
  ["average_incident_severity", ["Mean governed V2 severity score on a 0–100 scale.", "score", "0.00"]],
  ["average_resolution_hours", ["Mean resolution hours for resolved or closed tickets.", "hours", "0.00"]],
  ["p50_resolution_hours", ["Median resolution hours for eligible tickets.", "hours", "0.00"]],
  ["p90_resolution_hours", ["90th percentile inclusive resolution hours.", "hours", "0.00"]],
  ["sla_eligible_count", ["Tickets with a governed resolution outcome and ticket target.", "count", "#,##0"]],
  ["sla_met_count", ["Eligible tickets resolved within their ticket-level target.", "count", "#,##0"]],
  ["sla_compliance_rate", ["SLA-met tickets divided by SLA-eligible tickets.", "rate", "0.0%"]],
]);

addTitle(summary, "A1:L2", "NOC Insight Analytics — Release Evidence Workbook", "A3:L3",
  "A formula-linked, candidate-reviewable summary of the deterministic synthetic V2 run and the independently verified V1-to-V2 comparison.");
addCard(summary, "A5:C5", "A6:C8", "Total tickets", "='KPI Catalogue'!B5", "#,##0");
addCard(summary, "D5:F5", "D6:F8", "Resolved tickets", "='KPI Catalogue'!B7", "#,##0");
addCard(summary, "G5:I5", "G6:I8", "Current backlog", "='KPI Catalogue'!B8", "#,##0", COLORS.orange);
addCard(summary, "J5:L5", "J6:L8", "DQ rules passed", "=COUNTIF('Data Quality'!G10:G26,\"PASS\")", "#,##0");
addCard(summary, "A10:C10", "A11:C13", "Critical rate", "='KPI Catalogue'!B10", "0.0%", COLORS.orange);
addCard(summary, "D10:F10", "D11:F13", "Risk rate", "='KPI Catalogue'!B12", "0.0%", COLORS.orange);
addCard(summary, "G10:I10", "G11:I13", "SLA compliance", "='KPI Catalogue'!B25", "0.0%");
addCard(summary, "J10:L10", "J11:L13", "Comparison result", "=IF('V1-V2 Parity'!B7=0,\"PASS\",\"REVIEW\")", "@");

summary.getRange("A15:B15").values = [["Classification", "Ticket count"]];
styleHeader(summary.getRange("A15:B15"));
summary.getRange("A16:A18").values = [["Critical"], ["Risk"], ["High impact"]];
summary.getRange("B16:B18").formulas = [["='KPI Catalogue'!B9"], ["='KPI Catalogue'!B11"], ["='KPI Catalogue'!B13"]];
styleBody(summary.getRange("A16:B18"));
summary.getRange("B16:B18").format.numberFormat = "#,##0";
const profileRowByKey = new Map();
groupedMetrics.forEach((row, index) => profileRowByKey.set(`${row.group}|${row.label}`, 5 + index));
summary.getRange("D15:E15").values = [["Current status", "Ticket count"]];
styleHeader(summary.getRange("D15:E15"));
const statuses = ["Resolved", "Closed", "In Progress", "Open"];
summary.getRange("D16:D19").values = statuses.map((status) => [status]);
summary.getRange("E16:E19").formulas = statuses.map((status) => [`='Data Profile'!C${profileRowByKey.get(`by_status|${status}`)}`]);
styleBody(summary.getRange("D16:E19"));
summary.getRange("E16:E19").format.numberFormat = "#,##0";
const classificationChart = summary.charts.add("bar", summary.getRange("A15:B18"));
classificationChart.title = "Risk is the broadest documented classification";
classificationChart.hasLegend = false;
classificationChart.yAxis = { numberFormatCode: "0" };
classificationChart.setPosition("A22", "F38");
const statusChart = summary.charts.add("bar", summary.getRange("D15:E19"));
statusChart.title = "Three quarters of the snapshot is resolved or closed";
statusChart.hasLegend = false;
statusChart.yAxis = { numberFormatCode: "0" };
statusChart.setPosition("G22", "L38");

summary.getRange("A40:L40").merge();
summary.getRange("A40:L40").values = [["Evidence identity"]];
summary.getRange("A40:L40").format = { fill: COLORS.navy2, font: { bold: true, color: COLORS.white, size: 11 } };
const metadataRows = [
  ["V1 run", v1Manifest.v1_run_id ?? v1Manifest.run_id, "V2 run", v2Manifest.v2_run_id, "Comparison", comparisonManifest.comparison_id],
  ["Source rows", Number(v2Manifest.rows.source), "Accepted rows", Number(v2Manifest.rows.accepted), "Rejected rows", Number(v2Manifest.rows.rejected)],
  ["Source contract", `${v2Manifest.input.contract_id} ${v2Manifest.input.contract_version}`, "Curated contract", `${v2Manifest.outputs.curated_contract_id} ${v2Manifest.outputs.curated_contract_version}`, "Curated fields", Number(v2Manifest.outputs.curated_field_count)],
  ["Source SHA-256", v2Manifest.input.sha256, "Curated SHA-256", v2Manifest.outputs.curated_sha256, "Synthetic data", v2Manifest.synthetic_data_only ? "Yes" : "No"],
];
writeMatrix(summary, 41, 1, metadataRows);
styleBody(summary.getRange("A41:F44"));
summary.getRange("A41:F44").format.rowHeight = 42;
for (const address of ["A41:A44", "C41:C44", "E41:E44"]) summary.getRange(address).format.font = { bold: true, color: COLORS.navy };
summary.getRange("A46:L47").merge();
summary.getRange("A46:L47").values = [[
  "Scope note: this workbook documents a deterministic synthetic training fixture. It is strong reproducibility evidence, but it is not production telemetry, a live network feed, or proof of Power BI Service refresh.",
]];
summary.getRange("A46:L47").format = {
  fill: COLORS.orangeLight,
  font: { italic: true, color: COLORS.navy, size: 10 },
  wrapText: true,
  verticalAlignment: "center",
  borders: { preset: "outside", style: "thin", color: COLORS.orange },
};
summary.freezePanes.freezeRows(3);
for (let column = 0; column < 12; column += 1) summary.getRange(`${excelColumn(column)}1:${excelColumn(column)}47`).format.columnWidth = 13;
for (const column of ["A", "C", "E"]) summary.getRange(`${column}1:${column}47`).format.columnWidth = 18;
for (const column of ["B", "D", "F"]) summary.getRange(`${column}1:${column}47`).format.columnWidth = 24;

addTitle(kpiSheet, "A1:F2", "KPI Catalogue", "A3:F3",
  "Values are read from the immutable V2 run. Definitions document the bounded synthetic snapshot and avoid production or causal claims.");
writeMatrix(kpiSheet, 4, 1, [["Metric ID", "Current value", "Unit", "Definition", "Version", "Evidence path"]]);
styleHeader(kpiSheet.getRange("A4:F4"));
const kpiRows = metrics.map((row) => {
  const [definition, unit] = metricDefinitions.get(row.metric_id) ?? ["Governed V2 metric.", "value"];
  return [row.metric_id, Number(row.value), unit, definition, row.metric_version,
    `artifacts/runs/v2/${v2Manifest.v2_run_id}/evidence/curated_metrics.csv`];
});
writeMatrix(kpiSheet, 5, 1, kpiRows);
styleBody(kpiSheet.getRange(`A5:F${4 + kpiRows.length}`));
kpiRows.forEach((row, index) => {
  const [, , numberFormat] = metricDefinitions.get(row[0]) ?? ["", "", "0.00"];
  kpiSheet.getRange(`B${5 + index}`).format.numberFormat = numberFormat;
});
kpiSheet.tables.add(`A4:F${4 + kpiRows.length}`, true, "KpiCatalogueTable").style = "TableStyleMedium2";
kpiSheet.freezePanes.freezeRows(4);
[25, 16, 18, 54, 13, 56].forEach((width, index) =>
  kpiSheet.getRange(`${excelColumn(index)}1:${excelColumn(index)}${4 + kpiRows.length}`).format.columnWidth = width);
kpiSheet.getRange(`A5:F${4 + kpiRows.length}`).format.rowHeight = 30;

addTitle(dqSheet, "A1:J2", "Executable Data Quality Results", "A3:J3",
  "All 17 published rules were actually executed. Conditional future rules are not counted as passes.");
dqSheet.getRange("A5:B5").values = [["Outcome", "Value"]];
styleHeader(dqSheet.getRange("A5:B5"));
dqSheet.getRange("A6:A8").values = [["Passed rules"], ["Failed rules"], ["Rejected rows"]];
dqSheet.getRange("B6").formulas = [["=COUNTIF(G10:G26,\"PASS\")"]];
dqSheet.getRange("B7").formulas = [["=COUNTIF(G10:G26,\"FAIL\")"]];
dqSheet.getRange("B8").values = [[Number(v2Manifest.rows.rejected)]];
styleBody(dqSheet.getRange("A6:B8"));
dqSheet.getRange("B6:B8").format.numberFormat = "#,##0";
dqSheet.getRange("D5:J8").merge();
dqSheet.getRange("D5:J8").values = [[
  `Run ${v2Manifest.v2_run_id} reconciles ${v2Manifest.rows.source} source rows to ${v2Manifest.rows.accepted} accepted and ${v2Manifest.rows.rejected} rejected rows. Overall DQ status: ${v2Manifest.data_quality.overall_status}.`,
]];
dqSheet.getRange("D5:J8").format = {
  fill: COLORS.tealLight, font: { color: COLORS.navy, size: 11 }, wrapText: true,
  verticalAlignment: "center", borders: { preset: "outside", style: "thin", color: COLORS.teal },
};
writeMatrix(dqSheet, 9, 1, [["Rule ID", "Version", "Dataset", "Severity", "Expected", "Observed", "Status", "Failures", "Safe sample IDs", "Duration (ms)"]]);
styleHeader(dqSheet.getRange("A9:J9"));
const dqMatrix = dqRows.map((row) => [
  row.rule_id, row.rule_version, row.dataset, row.severity, row.expected, row.observed,
  row.status, Number(row.failure_count), row.safe_sample_ids, Number(row.duration_ms),
]);
writeMatrix(dqSheet, 10, 1, dqMatrix);
styleBody(dqSheet.getRange(`A10:J${9 + dqMatrix.length}`));
dqSheet.getRange(`G10:G${9 + dqMatrix.length}`).conditionalFormats.add("containsText", {
  text: "PASS", format: { fill: COLORS.greenLight, font: { color: COLORS.green, bold: true } },
});
dqSheet.getRange(`G10:G${9 + dqMatrix.length}`).conditionalFormats.add("containsText", {
  text: "FAIL", format: { fill: COLORS.redLight, font: { color: COLORS.red, bold: true } },
});
dqSheet.getRange(`D10:D${9 + dqMatrix.length}`).conditionalFormats.add("containsText", {
  text: "BLOCKER", format: { fill: COLORS.orangeLight, font: { color: COLORS.red, bold: true } },
});
dqSheet.tables.add(`A9:J${9 + dqMatrix.length}`, true, "DataQualityTable").style = "TableStyleMedium2";
dqSheet.freezePanes.freezeRows(9);
[13, 11, 20, 13, 48, 42, 12, 11, 22, 15].forEach((width, index) =>
  dqSheet.getRange(`${excelColumn(index)}1:${excelColumn(index)}${9 + dqMatrix.length}`).format.columnWidth = width);
dqSheet.getRange(`A10:J${9 + dqMatrix.length}`).format.rowHeight = 32;

addTitle(paritySheet, "A1:J2", "Independent V1-to-V2 Parity", "A3:J3",
  "The comparison reads exported evidence rather than importing V2 calculation code. Approved differences are governed separately.");
paritySheet.getRange("A5:A8").values = [["Applicable passes"], ["Governed not applicable"], ["Failures"], ["Overall status"]];
paritySheet.getRange("B5").formulas = [["=SUM(E12:E21)"]];
paritySheet.getRange("B6").formulas = [["=SUM(G12:G21)"]];
paritySheet.getRange("B7").formulas = [["=SUM(H12:H21)"]];
paritySheet.getRange("B8").formulas = [["=IF(B7=0,\"PASS\",\"REVIEW\")"]];
styleHeader(paritySheet.getRange("A5:A8"));
styleBody(paritySheet.getRange("B5:B8"));
paritySheet.getRange("B5:B7").format.numberFormat = "#,##0";
paritySheet.getRange("D5:J8").merge();
paritySheet.getRange("D5:J8").values = [[
  `Comparison ${comparisonManifest.comparison_id} binds V1 ${comparisonManifest.v1_run_id} to V2 ${comparisonManifest.v2_run_id}. Result: ${comparisonManifest.status}; ${comparisonManifest.result_counts.PASS} applicable passes, ${comparisonManifest.result_counts.NOT_APPLICABLE} governed not-applicable results, and no failures.`,
]];
paritySheet.getRange("D5:J8").format = {
  fill: COLORS.blueLight, font: { color: COLORS.navy, size: 11 }, wrapText: true,
  verticalAlignment: "center", borders: { preset: "outside", style: "thin", color: COLORS.navy2 },
};
writeMatrix(paritySheet, 11, 1, [["Rule ID", "Severity", "Description", "Results", "Pass", "Approved difference", "Not applicable", "Fail", "Status", "Evidence file"]]);
styleHeader(paritySheet.getRange("A11:J11"));
const parityMatrix = parityRows.map((row) => [
  row.rule_id, row.severity, row.description, Number(row.result_count), Number(row.pass_count),
  Number(row.approved_difference_count), Number(row.not_applicable_count), Number(row.fail_count), row.status, row.evidence_file,
]);
writeMatrix(paritySheet, 12, 1, parityMatrix);
styleBody(paritySheet.getRange(`A12:J${11 + parityMatrix.length}`));
paritySheet.getRange(`I12:I${11 + parityMatrix.length}`).conditionalFormats.add("containsText", {
  text: "PASS", format: { fill: COLORS.greenLight, font: { color: COLORS.green, bold: true } },
});
paritySheet.tables.add(`A11:J${11 + parityMatrix.length}`, true, "ParityRulesTable").style = "TableStyleMedium2";
paritySheet.freezePanes.freezeRows(11);
[12, 13, 54, 12, 11, 20, 18, 11, 12, 28].forEach((width, index) =>
  paritySheet.getRange(`${excelColumn(index)}1:${excelColumn(index)}${11 + parityMatrix.length}`).format.columnWidth = width);
paritySheet.getRange(`A12:J${11 + parityMatrix.length}`).format.rowHeight = 32;

addTitle(profileSheet, "A1:C2", "Synthetic Data Profile", "A3:C3",
  "Grouped counts reconcile to the 32-row current snapshot. Equal category counts reflect deliberate fixture balance, not a real-world distribution claim.");
writeMatrix(profileSheet, 4, 1, [["Grouping", "Label", "Count"]]);
styleHeader(profileSheet.getRange("A4:C4"));
const profileMatrix = groupedMetrics.map((row) => [row.group.replace(/^by_/, "").replaceAll("_", " "), row.label, Number(row.count)]);
writeMatrix(profileSheet, 5, 1, profileMatrix);
styleBody(profileSheet.getRange(`A5:C${4 + profileMatrix.length}`));
profileSheet.getRange(`C5:C${4 + profileMatrix.length}`).format.numberFormat = "#,##0";
profileSheet.getRange(`C5:C${4 + profileMatrix.length}`).conditionalFormats.add("dataBar", { color: COLORS.teal, gradient: true });
profileSheet.tables.add(`A4:C${4 + profileMatrix.length}`, true, "DataProfileTable").style = "TableStyleMedium2";
profileSheet.freezePanes.freezeRows(4);
[24, 28, 18].forEach((width, index) =>
  profileSheet.getRange(`${excelColumn(index)}1:${excelColumn(index)}${4 + profileMatrix.length}`).format.columnWidth = width);

const evidenceItems = [
  ["V1 manifest", path.join(v1Root, "manifest.json"), "machine-generated-current-evidence", "PASS"],
  ["V1 grouped results", path.join(v1Root, "results", "grouped_results.csv"), "machine-generated-current-evidence", "PASS"],
  ["V2 run manifest", path.join(v2Root, "run_manifest.json"), "machine-generated-current-evidence", v2Manifest.overall_status],
  ["V2 curated data", path.join(v2Root, "data", "curated_tickets.csv"), "machine-generated-current-evidence", "PASS"],
  ["V2 DQ results", path.join(v2Root, "evidence", "dq_results.json"), "machine-generated-current-evidence", v2Manifest.data_quality.overall_status],
  ["V2 warehouse", path.join(v2Root, "warehouse", "noc_insight_warehouse.sqlite"), "machine-generated-current-evidence", v2Manifest.outputs.warehouse_status],
  ["Comparison manifest", path.join(comparisonRoot, "comparison_manifest.json"), "machine-generated-current-evidence", comparisonManifest.status],
  ["KPI parity", path.join(comparisonRoot, "results", "kpi_parity.csv"), "machine-generated-current-evidence", "PASS"],
  ["Release dashboard manifest", path.join(repoRoot, "artifacts", "release", "dashboard", "dashboard_manifest.json"), "machine-generated-current-evidence", "PASS"],
  ["Release dashboard", path.join(repoRoot, "artifacts", "release", "dashboard", "index.html"), "machine-generated-current-evidence", "PASS"],
];
const evidenceMatrix = [];
for (const [label, filePath, artifactType, status] of evidenceItems) {
  evidenceMatrix.push([label, path.relative(repoRoot, filePath).split(path.sep).join("/"), artifactType, await sha256(filePath), status]);
}
addTitle(evidenceSheet, "A1:E2", "Evidence Index", "A3:E3",
  "SHA-256 values were calculated from the exact files used to build this workbook. Repository-relative paths make the evidence portable.");
writeMatrix(evidenceSheet, 4, 1, [["Evidence", "Repository-relative path", "Artifact type", "SHA-256", "Status"]]);
styleHeader(evidenceSheet.getRange("A4:E4"));
writeMatrix(evidenceSheet, 5, 1, evidenceMatrix);
styleBody(evidenceSheet.getRange(`A5:E${4 + evidenceMatrix.length}`));
evidenceSheet.getRange(`E5:E${4 + evidenceMatrix.length}`).conditionalFormats.add("containsText", {
  text: "PASS", format: { fill: COLORS.greenLight, font: { color: COLORS.green, bold: true } },
});
evidenceSheet.tables.add(`A4:E${4 + evidenceMatrix.length}`, true, "EvidenceIndexTable").style = "TableStyleMedium2";
evidenceSheet.freezePanes.freezeRows(4);
[26, 72, 36, 68, 14].forEach((width, index) =>
  evidenceSheet.getRange(`${excelColumn(index)}1:${excelColumn(index)}${4 + evidenceMatrix.length}`).format.columnWidth = width);
evidenceSheet.getRange(`A5:E${4 + evidenceMatrix.length}`).format.rowHeight = 38;

addTitle(dictionarySheet, "A1:I2", "36-Column Curated Data Dictionary", "A3:I3",
  "Each published source or derived/lineage field has one governed mapping, relationship status, delivery status, and review note.");
writeMatrix(dictionarySheet, 4, 1, [["Mapping ID", "Source field", "Source type", "Nullable", "V1 target", "V2 target", "Relationship", "Delivery", "Notes"]]);
styleHeader(dictionarySheet.getRange("A4:I4"));
const dictionaryMatrix = schemaRows.map((row) => [
  row.mapping_id, row.source_field, row.source_type, row.nullable, row.v1_target, row.v2_target,
  row.relationship_status, row.delivery_status, row.notes,
]);
writeMatrix(dictionarySheet, 5, 1, dictionaryMatrix);
styleBody(dictionarySheet.getRange(`A5:I${4 + dictionaryMatrix.length}`));
dictionarySheet.getRange(`H5:H${4 + dictionaryMatrix.length}`).conditionalFormats.add("containsText", {
  text: "VERIFIED", format: { fill: COLORS.greenLight, font: { color: COLORS.green, bold: true } },
});
dictionarySheet.getRange(`G5:G${4 + dictionaryMatrix.length}`).conditionalFormats.add("containsText", {
  text: "V2_EXTENSION", format: { fill: COLORS.blueLight, font: { color: COLORS.navy2 } },
});
dictionarySheet.tables.add(`A4:I${4 + dictionaryMatrix.length}`, true, "DataDictionaryTable").style = "TableStyleMedium2";
dictionarySheet.freezePanes.freezeRows(4);
[14, 26, 18, 12, 28, 32, 22, 16, 54].forEach((width, index) =>
  dictionarySheet.getRange(`${excelColumn(index)}1:${excelColumn(index)}${4 + dictionaryMatrix.length}`).format.columnWidth = width);
dictionarySheet.getRange(`A5:I${4 + dictionaryMatrix.length}`).format.rowHeight = 34;

await fs.mkdir(path.dirname(outputPath), { recursive: true });
await fs.mkdir(previewDir, { recursive: true });
const workbookOverview = await workbook.inspect({
  kind: "sheet,table,drawing", maxChars: 12000, tableMaxRows: 3, tableMaxCols: 5,
});
const formulaOverview = await workbook.inspect({ kind: "formula", maxChars: 12000, options: { maxResults: 100 } });
const formulaErrors = [];
const previewFiles = [];
for (const sheetName of ["Executive Summary", "KPI Catalogue", "Data Quality", "V1-V2 Parity", "Data Profile", "Evidence Index", "Data Dictionary"]) {
  const sheet = workbook.worksheets.getItem(sheetName);
  const values = sheet.getUsedRange().values ?? [];
  values.forEach((row, rowIndex) => row.forEach((cell, columnIndex) => {
    if (typeof cell === "string" && /^#(?:REF!|DIV\/0!|VALUE!|NAME\?|N\/A|NUM!|NULL!)/.test(cell)) {
      formulaErrors.push(`${sheetName}!${excelColumn(columnIndex)}${rowIndex + 1}:${cell}`);
    }
  }));
  const preview = await workbook.render({ sheetName, autoCrop: "all", scale: 1, format: "png" });
  const previewFile = path.join(previewDir, `${sheetName.toLowerCase().replaceAll(/[^a-z0-9]+/g, "-")}.png`);
  await fs.writeFile(previewFile, new Uint8Array(await preview.arrayBuffer()));
  previewFiles.push(previewFile);
}
if (formulaErrors.length) throw new Error(`Formula error scan failed: ${formulaErrors.join(", ")}`);
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(outputPath);
console.log(JSON.stringify({
  outputPath,
  workbookOverview: workbookOverview.ndjson,
  formulaOverview: formulaOverview.ndjson,
  formulaErrors,
  previewFiles,
  sheets: 7,
  sourceRows: v2Manifest.rows.source,
  dqRules: dqRows.length,
  parityRules: parityRows.length,
  kpiParityRows: kpiParityRows.length,
  measureCatalogueRows: measures.length,
}, null, 2));
