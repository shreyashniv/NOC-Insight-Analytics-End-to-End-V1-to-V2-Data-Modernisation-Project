"""Configuration, contract catalogue and command-line interface tests."""

from __future__ import annotations

from contextlib import redirect_stdout
from io import StringIO
import json
import unittest

from noc_insight.cli import _parser, main
from noc_insight.config import load_json_yaml, load_settings, stable_json_hash
from noc_insight.etl.transform import CURATED_FIELDS

from support import CONTRACT_PATH, REPOSITORY_ROOT, RULES_PATH, SETTINGS_PATH


class ContractAndCliTests(unittest.TestCase):
    def test_settings_resolve_governed_files(self) -> None:
        settings = load_settings(SETTINGS_PATH)
        self.assertTrue(settings.synthetic_data_only)
        self.assertTrue(settings.fail_on_rejected_rows)
        self.assertTrue(settings.build_warehouse)
        self.assertTrue(settings.build_dashboard)
        self.assertEqual(settings.contract_file, CONTRACT_PATH.resolve())
        self.assertEqual(settings.rules_file, RULES_PATH.resolve())

    def test_contract_and_rule_ids_are_complete_and_unique(self) -> None:
        contract = load_json_yaml(CONTRACT_PATH)
        catalogue = load_json_yaml(RULES_PATH)
        rule_ids = [str(item["rule_id"]) for item in catalogue["rules"]]
        core = {
            "ING-001", "ING-002", "CON-001", "CON-002", "KEY-001", "KEY-002", "DOM-001",
            "DOM-002", "NUM-001", "TIME-001", "TIME-003", "DER-001", "LIN-001",
            "TRN-001", "PRIV-001", "REF-001", "REC-001",
        }
        self.assertEqual(len(rule_ids), len(set(rule_ids)))
        self.assertEqual(set(rule_ids), core)
        self.assertEqual(contract["contract_id"], "noc-ticket-curated-v2")
        self.assertTrue(contract["synthetic_data_only"])
        source_schema = json.loads((REPOSITORY_ROOT / "shared" / "data" / "contracts" / "tickets_source.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(contract["source_contract_id"], "tickets-source-v2.0.0")
        self.assertEqual(contract["source_required_fields"], source_schema["required"])
        self.assertEqual(contract["output_fields"], CURATED_FIELDS)
        governed_fields = contract["source_required_fields"] + contract["derived_fields"]
        self.assertEqual(set(governed_fields), set(CURATED_FIELDS))
        self.assertEqual(len(governed_fields), len(set(governed_fields)))
        self.assertEqual(len(contract["output_fields"]), 36)
        self.assertRegex(stable_json_hash(catalogue), r"^[0-9a-f]{64}$")

    def test_validate_config_cli_emits_machine_readable_pass(self) -> None:
        output = StringIO()
        with redirect_stdout(output):
            code = main(["validate-config", "--config", str(SETTINGS_PATH)])
        result = json.loads(output.getvalue())
        self.assertEqual(code, 0)
        self.assertEqual(result["overall_status"], "PASS")
        self.assertEqual(result["contract_id"], "noc-ticket-curated-v2")
        self.assertEqual(result["source_contract_id"], "tickets-source-v2.0.0")
        self.assertEqual(result["curated_output_field_count"], 36)
        self.assertEqual(result["rule_count"], 17)

    def test_cli_help_lists_all_safe_local_commands(self) -> None:
        output = StringIO()
        with redirect_stdout(output), self.assertRaises(SystemExit) as raised:
            main(["--help"])
        self.assertEqual(raised.exception.code, 0)
        rendered = output.getvalue()
        for command in ("pipeline", "validate-config", "dashboard", "serve"):
            self.assertIn(command, rendered)

    def test_serve_is_read_only_and_rejects_rebuild_arguments(self) -> None:
        with self.assertRaises(SystemExit) as raised:
            _parser().parse_args(["serve", "--dashboard-dir", "dashboard", "--input", "curated.csv"])
        self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
