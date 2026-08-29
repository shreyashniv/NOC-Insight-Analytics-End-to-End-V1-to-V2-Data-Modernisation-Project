"""Cross-file contract tests for the source-controlled Power BI build pack."""

from __future__ import annotations

import csv
import re
import unittest
from pathlib import Path


V2_ROOT = Path(__file__).resolve().parents[1]
BI_ROOT = V2_ROOT / "bi"
M_PATH = BI_ROOT / "powerquery" / "NOCInsightModel.m"
DAX_PATH = BI_ROOT / "dax" / "measures.dax"


def _csv_rows(name: str) -> list[dict[str, str]]:
    with (BI_ROOT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _query_names(m_text: str) -> set[str]:
    matches = re.finditer(
        r'^shared\s+(?:#"([^"]+)"|([A-Za-z_][A-Za-z0-9_]*))\s*=',
        m_text,
        flags=re.MULTILINE,
    )
    return {match.group(1) or match.group(2) for match in matches}


class PowerBIStaticContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.m_text = M_PATH.read_text(encoding="utf-8")
        cls.dax_text = DAX_PATH.read_text(encoding="utf-8")
        cls.semantic_text = (BI_ROOT / "semantic-model.md").read_text(encoding="utf-8")
        cls.relationships = _csv_rows("relationships.csv")
        cls.parameters = _csv_rows("parameters.csv")
        cls.visuals = _csv_rows("visuals.csv")
        cls.measures = _csv_rows("measures.csv")

    def test_table_names_match_m_dax_relationships_and_semantic_model(self) -> None:
        expected_tables = {
            "Stg Tickets", "Dim Date", "Dim Region", "Dim Site", "Dim Product Area",
            "Dim Priority", "Dim Status", "Dim Category", "Dim Root Cause",
            "Dim Owning Team", "Fact Ticket", "Run Manifest", "Data Quality Results",
        }
        query_names = _query_names(self.m_text)
        self.assertTrue(expected_tables.issubset(query_names))
        for table in expected_tables:
            self.assertIn(f"`{table}`", self.semantic_text)
        dax_tables = set(re.findall(r"'([^']+)'\[[^]]+\]", self.dax_text))
        self.assertTrue(dax_tables.issubset(query_names))
        relationship_tables = {
            row[column]
            for row in self.relationships
            for column in ("from_table", "to_table")
            if row[column] != "NOT_APPLICABLE"
        }
        self.assertTrue(relationship_tables.issubset(query_names))
        for compact in (
            "StgTickets", "DimDate", "DimRegion", "DimSite", "DimProductArea",
            "DimPriority", "DimStatus", "DimCategory", "DimRootCause",
            "DimOwningTeam", "FactTicket", "RunManifest", "DataQualityResults",
        ):
            self.assertNotRegex(self.m_text, rf"^shared\s+{compact}\s*=", compact)

    def test_parameter_catalog_matches_m_declarations_and_usage(self) -> None:
        catalogued = {row["parameter_name"] for row in self.parameters}
        self.assertEqual(
            catalogued,
            {"pRunRoot", "pExpectedContractVersion", "pExpectedSyntheticOnly"},
        )
        for row in self.parameters:
            self.assertEqual(row["required"], "true")
            self.assertIsNotNone(
                re.search(
                    rf"^shared\s+{re.escape(row['parameter_name'])}\s*=",
                    self.m_text,
                    flags=re.MULTILINE,
                ),
                row["parameter_name"],
            )
        synthetic = next(row for row in self.parameters if row["parameter_name"] == "pExpectedSyntheticOnly")
        self.assertEqual((synthetic["type"], synthetic["example"]), ("Logical", "true"))
        self.assertNotIn("pComparisonSummaryPath", self.m_text)
        self.assertNotIn("pComparisonSummaryPath", (BI_ROOT / "parameters.csv").read_text(encoding="utf-8"))

    def test_run_manifest_schema_and_synthetic_gate_match_dax(self) -> None:
        block = self.m_text.split('shared #"Run Manifest" = let', 1)[1].split(
            'shared #"Data Quality Results" = let', 1
        )[0]
        self.assertIn('{{"Name", "attribute"}, {"Value", "value"}}', block)
        self.assertIn('{{"attribute", type text}, {"value", type text}}', block)
        self.assertIn("pExpectedSyntheticOnly = true", self.m_text)
        self.assertIn("ManifestSyntheticOnly = pExpectedSyntheticOnly", block)
        self.assertIn("SyntheticChecked[synthetic_data_only]", block)
        self.assertIn("'Run Manifest'[attribute]", self.dax_text)
        self.assertIn("'Run Manifest'[value]", self.dax_text)
        staging = self.m_text.split('shared #"Stg Tickets" = let', 1)[1].split(
            'shared #"Dim Date" = let', 1
        )[0]
        self.assertIn('Table.RowCount(#"Run Manifest")', staging)

    def test_root_cause_join_and_relationship_are_complete(self) -> None:
        rows = [row for row in self.relationships if row["from_table"] == "Dim Root Cause"]
        self.assertEqual(len(rows), 1)
        relationship = rows[0]
        self.assertEqual(
            (
                relationship["from_column"], relationship["to_table"],
                relationship["to_column"], relationship["cardinality"],
                relationship["cross_filter"], relationship["active"],
            ),
            ("root_cause_key", "Fact Ticket", "root_cause_key", "one_to_many", "single", "true"),
        )
        self.assertIn(
            'Table.NestedJoin(R14, {"root_cause"}, #"Dim Root Cause", {"root_cause"}',
            self.m_text,
        )
        self.assertIn('{"root_cause_key"}, {"root_cause_key"}', self.m_text)
        self.assertGreaterEqual(self.m_text.count('Text.Trim(_) = ""'), 2)
        self.assertIn("`Fact Ticket[root_cause_key]`", self.semantic_text)

    def test_site_lookup_uses_dimension_grain(self) -> None:
        self.assertIn(
            'Table.NestedJoin(R4, {"site", "region"}, #"Dim Site", {"site", "region"}',
            self.m_text,
        )
        self.assertIn("joins on both `site` and `region`", self.semantic_text)

    def test_date_relationship_uses_fact_date_key(self) -> None:
        rows = [row for row in self.relationships if row["from_table"] == "Dim Date"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(
            (rows[0]["from_column"], rows[0]["to_table"], rows[0]["to_column"]),
            ("date_key", "Fact Ticket", "date_key"),
        )
        self.assertIn("`Dim Date[date_key]` filters `Fact Ticket[date_key]`", self.semantic_text)
        self.assertNotIn("`Dim Date[date_key]` filters `Fact Ticket[opened_date]`", self.semantic_text)

    def test_governed_band_boundaries_sorts_and_visual_fields_match(self) -> None:
        resolution = next(row for row in self.visuals if row["visual_id"] == "VIS-008")
        severity = next(row for row in self.visuals if row["visual_id"] == "VIS-010")
        self.assertIn("Resolution Band", resolution["fields_or_measures"])
        self.assertIn("Resolution Band Sort", resolution["interaction_and_filter_contract"])
        self.assertIn("Severity Band", severity["fields_or_measures"])
        self.assertIn("Severity Band Sort", severity["interaction_and_filter_contract"])
        for column in ("Resolution Band", "Resolution Band Sort", "Severity Band", "Severity Band Sort"):
            self.assertIn(f'"{column}"', self.m_text)
            self.assertIn(f"[{column}]", self.semantic_text)
        for boundary in (
            '[resolution_hours] < 4', '[resolution_hours] < 12', '[resolution_hours] < 24',
            '[incident_severity] < 35', '[incident_severity] < 65', '[incident_severity] < 80',
        ):
            self.assertIn(boundary, self.m_text)
        for label in (
            "Under 4h", "4 to <12h", "12 to <24h", "24h+", "Open / unresolved",
            "Low (0-34)", "Medium (35-64)", "High (65-79)", "Critical (80-100)",
        ):
            self.assertIn(label, self.m_text)
            self.assertIn(label, self.semantic_text)
        self.assertIn("Resolution hours cannot be negative", self.m_text)
        self.assertIn("Incident severity must be between 0 and 100", self.m_text)

    def test_unimplemented_comparison_visual_is_explicitly_deferred(self) -> None:
        comparison = next(row for row in self.visuals if row["visual_id"] == "VIS-028")
        self.assertEqual(comparison["delivery_status"], "DEFERRED")
        self.assertIn("no M-backed comparison source", comparison["interaction_and_filter_contract"])
        self.assertNotIn("Comparison Results", _query_names(self.m_text))

    def test_measure_catalog_dax_and_visual_bindings_are_consistent(self) -> None:
        catalogued = {row["measure_name"] for row in self.measures}
        dax_measures = set(re.findall(r"^([^/\r\n][^:\r\n]*?)\s*:=", self.dax_text, flags=re.MULTILINE))
        self.assertEqual(dax_measures, catalogued)
        visual_tokens = {
            token.strip()
            for row in self.visuals
            for token in row["fields_or_measures"].split(";")
        }
        required_visual_measures = {
            "Total Tickets", "Resolved Tickets", "Current Backlog", "SLA Compliance Rate",
            "Critical Incidents", "Risk Incidents", "High Impact Incidents",
            "Average Incident Severity", "Total Downtime Minutes", "Customers Affected",
            "Customer Minutes Impacted", "Average Resolution Hours", "P50 Resolution Hours",
            "P90 Resolution Hours", "SLA Eligible Tickets", "SLA Met Tickets",
            "Evidence Run ID", "Evidence Source Hash",
        }
        self.assertTrue(required_visual_measures.issubset(visual_tokens))
        self.assertTrue(required_visual_measures.issubset(catalogued))


if __name__ == "__main__":
    unittest.main()
