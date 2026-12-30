import hashlib
import unittest

from foundations.authority.controls.identity_binding import inspect_identity
from foundations.authority.controls.device_binding import inspect_device
from foundations.authority.controls.policy_binding import inspect_policy
from foundations.authority.controls.time_validation import inspect_time_window
from foundations.authority.controls.nonce_protection import inspect_nonce
from foundations.authority.controls.human_authority import inspect_human_authority
from foundations.authority.controls.admission_reconciliation import reconcile


class AdmissionControlTests(unittest.TestCase):

    def test_identity_never_authenticates_by_structure(self):
        record = {
            "user_id": "u1",
            "identity_evidence_ref": "e1",
            "verification_method": "method",
            "verifier_id": "v1",
            "verified_at": "2026-12-31T00:00:00Z",
        }
        result = inspect_identity(record)
        self.assertEqual(
            result["status"],
            "STRUCTURE_COMPLETE_NO_AUTHENTICATION",
        )
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")

    def test_device_never_authenticates_by_structure(self):
        record = {
            "device_id": "d1",
            "device_evidence_ref": "e1",
            "attestation_ref": "a1",
            "observed_at": "2026-12-31T00:00:00Z",
        }
        result = inspect_device(record)
        self.assertEqual(
            result["status"],
            "STRUCTURE_COMPLETE_NO_DEVICE_AUTHENTICATION",
        )

    def test_policy_hash_matches_supplied_bytes(self):
        content = b"policy-test"
        record = {
            "policy_version": "1",
            "policy_hash": hashlib.sha256(content).hexdigest(),
            "scope": "test-only",
        }
        result = inspect_policy(record, content)
        self.assertEqual(
            result["status"],
            "INTEGRITY_MATCH_NO_AUTHORITY",
        )
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")

    def test_policy_hash_mismatch_fails(self):
        result = inspect_policy(
            {
                "policy_version": "1",
                "policy_hash": "0" * 64,
                "scope": "test-only",
            },
            b"different",
        )
        self.assertEqual(result["status"], "INTEGRITY_MISMATCH")

    def test_policy_without_content_is_unknown(self):
        result = inspect_policy(
            {
                "policy_version": "1",
                "policy_hash": "0" * 64,
                "scope": "test-only",
            }
        )
        self.assertEqual(
            result["status"],
            "POLICY_CONTENT_NOT_SUPPLIED",
        )

    def test_time_requires_timezone_and_order(self):
        result = inspect_time_window({
            "issued_at": "2026-12-30T00:00:00Z",
            "expires_at": "2026-12-31T00:00:00Z",
        })
        self.assertEqual(
            result["status"],
            "TIME_FORMAT_AND_ORDER_VALID_NO_AUTHORITY",
        )

    def test_time_rejects_naive_timestamp(self):
        result = inspect_time_window({
            "issued_at": "2026-12-30T00:00:00",
            "expires_at": "2026-12-31T00:00:00",
        })
        self.assertEqual(
            result["status"],
            "INVALID_OR_UNKNOWN_TIME_WINDOW",
        )

    def test_nonce_replay_protection_not_claimed(self):
        result = inspect_nonce({"nonce": "n1"})
        self.assertEqual(
            result["status"],
            "REPLAY_PROTECTION_NOT_IMPLEMENTED",
        )

    def test_human_signature_is_not_authenticated(self):
        record = {
            "approver_id": "person1",
            "approval_evidence_ref": "e1",
            "approval_signature_ref": "s1",
            "approved_scope": "test",
            "approved_at": "2026-12-31T00:00:00Z",
            "decision": "APPROVE",
        }
        result = inspect_human_authority(record)
        self.assertEqual(
            result["status"],
            "STRUCTURE_COMPLETE_NO_AUTHENTICATION",
        )

    def test_reconciliation_never_grants_authority(self):
        evidence = {
            name: {"status": "PASS"}
            for name in (
                "identity", "device", "policy",
                "time", "nonce", "human_authority",
            )
        }
        result = reconcile(evidence)
        self.assertEqual(
            result["status"],
            "ADMISSION_NOT_ESTABLISHED",
        )
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")

    def test_missing_reconciliation_controls_are_reported(self):
        result = reconcile({})
        self.assertFalse(result["details"]["all_controls_present"])
        self.assertEqual(
            len(result["details"]["missing_controls"]),
            6,
        )

    def test_every_control_keeps_execution_closed(self):
        results = [
            inspect_identity(None),
            inspect_device(None),
            inspect_policy(None),
            inspect_time_window(None),
            inspect_nonce(None),
            inspect_human_authority(None),
            reconcile(None),
        ]
        for item in results:
            self.assertEqual(item["execution"], "NOT_PERFORMED")
            self.assertFalse(item["production_authorized"])


if __name__ == "__main__":
    unittest.main()
