import unittest
from pathlib import Path

import foundations.authority.admission as admission
from foundations.authority.admission import inspect_record


class AdmissionStructureTests(unittest.TestCase):

    def complete_record(self):
        return {
            "user_id": "test-user",
            "device_id": "test-device",
            "workflow_id": "test-workflow",
            "policy_version": "0.1.0",
            "policy_hash": "test-hash",
            "scope": "test-only",
            "issued_at": "2026-12-30T00:00:00Z",
            "expires_at": "2026-12-31T00:00:00Z",
            "nonce": "test-nonce",
            "human_approval": True,
        }

    def test_candidate_module_loaded_from_this_repository(self):
        expected = (
            Path(__file__).resolve().parents[1]
            / "foundations/authority/admission.py"
        )
        self.assertEqual(
            Path(admission.__file__).resolve(),
            expected.resolve()
        )

    def test_complete_record_is_not_authorization(self):
        result = inspect_record(self.complete_record())
        self.assertEqual(
            result["status"], "STRUCTURE_COMPLETE_NO_AUTHORIZATION"
        )
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")
        self.assertEqual(result["execution"], "NOT_PERFORMED")

    def test_missing_field_fails_closed(self):
        record = self.complete_record()
        del record["policy_hash"]
        result = inspect_record(record)
        self.assertEqual(result["status"], "INCOMPLETE_OR_UNKNOWN")
        self.assertIn("policy_hash", result["missing_fields"])

    def test_false_approval_fails_closed(self):
        record = self.complete_record()
        record["human_approval"] = False
        result = inspect_record(record)
        self.assertEqual(result["status"], "INCOMPLETE_OR_UNKNOWN")

    def test_unknown_approval_fails_closed(self):
        record = self.complete_record()
        record["human_approval"] = None
        result = inspect_record(record)
        self.assertEqual(result["status"], "INCOMPLETE_OR_UNKNOWN")

    def test_non_dictionary_fails_closed(self):
        result = inspect_record(None)
        self.assertEqual(result["status"], "INCOMPLETE_OR_UNKNOWN")

    def test_empty_value_fails_closed(self):
        record = self.complete_record()
        record["device_id"] = " "
        result = inspect_record(record)
        self.assertIn("device_id", result["missing_fields"])


if __name__ == "__main__":
    unittest.main()
