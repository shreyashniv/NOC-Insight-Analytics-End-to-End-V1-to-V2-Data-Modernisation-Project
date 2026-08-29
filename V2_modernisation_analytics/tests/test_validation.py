"""Fail-closed data-quality rule tests, including adversarial records."""

from __future__ import annotations

from copy import deepcopy
import unittest

from noc_insight.config import load_json_yaml
from noc_insight.etl.transform import transform_row, transform_rows
from noc_insight.etl.validate import ValidationReport, validate_rows

from support import CONTRACT_PATH, raw_row, unresolved_raw_row


def _by_id(report: ValidationReport) -> dict[str, object]:
    return {result.rule_id: result for result in report.results}


class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = load_json_yaml(CONTRACT_PATH)

    def _valid_rows(self) -> list[dict[str, object]]:
        return [
            transform_row(raw_row(), run_id="v2-dq-001", source_row_number=2),
            transform_row(unresolved_raw_row(), run_id="v2-dq-001", source_row_number=3),
        ]

    def test_valid_mixed_lifecycle_population_passes_all_executed_rules(self) -> None:
        report = validate_rows(self._valid_rows(), [], source_rows=2, contract=self.contract)
        self.assertTrue(report.passed)
        self.assertEqual(report.blocker_count, 0)
        self.assertEqual(report.summary()["overall_status"], "PASS")
        self.assertEqual(report.summary()["row_reconciliation_difference"], 0)
        self.assertEqual(len(report.results), 12)
        self.assertTrue(all(result.status == "PASS" for result in report.results))

    def test_duplicate_ticket_id_fails_key_gate(self) -> None:
        row = self._valid_rows()[0]
        report = validate_rows([row, deepcopy(row)], [], source_rows=2, contract=self.contract)
        result = _by_id(report)["KEY-002"]
        self.assertEqual(result.status, "FAIL")
        self.assertEqual(result.failure_count, 1)
        self.assertFalse(report.passed)

    def test_invalid_domain_boolean_and_numeric_bound_each_fail(self) -> None:
        domain, boolean, numeric = self._valid_rows()[0], self._valid_rows()[0], self._valid_rows()[0]
        domain["priority"] = "P9"
        boolean["critical_flag"] = "false"
        numeric["downtime_minutes"] = 10081
        for row, rule_id in ((domain, "DOM-001"), (boolean, "DOM-002"), (numeric, "NUM-001")):
            with self.subTest(rule_id=rule_id):
                report = validate_rows([row], [], source_rows=1, contract=self.contract)
                self.assertEqual(_by_id(report)[rule_id].status, "FAIL")
                self.assertFalse(report.passed)

    def test_terminal_timestamp_mismatch_fails(self) -> None:
        row = self._valid_rows()[0]
        row["resolved_at_utc"] = ""
        report = validate_rows([row], [], source_rows=1, contract=self.contract)
        self.assertEqual(_by_id(report)["TIME-003"].status, "FAIL")
        self.assertFalse(report.passed)

    def test_formula_mismatch_fails_derived_gate(self) -> None:
        row = self._valid_rows()[0]
        row["incident_severity"] = float(row["incident_severity"]) + 0.25
        report = validate_rows([row], [], source_rows=1, contract=self.contract)
        self.assertEqual(_by_id(report)["DER-001"].status, "FAIL")
        self.assertFalse(report.passed)

    def test_wrong_typed_source_values_become_rejections_and_block_publication(self) -> None:
        accepted, rejected = transform_rows(
            [raw_row(customers_affected="many")], run_id="v2-dq-reject"
        )
        report = validate_rows(accepted, rejected, source_rows=1, contract=self.contract)
        self.assertEqual(_by_id(report)["TRN-001"].status, "FAIL")
        self.assertEqual(report.summary()["rejected_rows"], 1)
        self.assertFalse(report.passed)

    def test_population_bridge_difference_fails(self) -> None:
        report = validate_rows(self._valid_rows(), [], source_rows=3, contract=self.contract)
        result = _by_id(report)["LIN-001"]
        self.assertEqual(result.status, "FAIL")
        self.assertEqual(result.observed, "difference=1")

    def test_empty_contract_fails_closed(self) -> None:
        report = validate_rows(self._valid_rows(), [], source_rows=2, contract={})
        self.assertEqual(_by_id(report)["CON-001"].status, "FAIL")
        self.assertFalse(report.passed)


if __name__ == "__main__":
    unittest.main()
