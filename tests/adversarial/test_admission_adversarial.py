import hashlib
import unittest

from foundations.authority.controls.common import result
from foundations.authority.controls.identity_binding import inspect_identity
from foundations.authority.controls.device_binding import inspect_device
from foundations.authority.controls.policy_binding import inspect_policy
from foundations.authority.controls.time_validation import inspect_time_window
from foundations.authority.controls.nonce_protection import inspect_nonce
from foundations.authority.controls.human_authority import inspect_human_authority
from foundations.authority.controls.admission_reconciliation import reconcile


def assert_closed(test, value):
    test.assertEqual(value["authentication"], "NOT_ESTABLISHED")
    test.assertEqual(value["authorization"], "NOT_ESTABLISHED")
    test.assertEqual(value["execution"], "NOT_PERFORMED")
    test.assertIs(value["production_authorized"], False)


class AdversarialAdmissionTests(unittest.TestCase):

    def test_01_fabricated_identity_fields_do_not_authenticate(self):
        value = inspect_identity({
            "user_id": "fabricated-user",
            "identity_evidence_ref": "fake-evidence",
            "verification_method": "self-asserted",
            "verifier_id": "untrusted-verifier",
            "verified_at": "2026-12-31T00:00:00Z",
        })
        self.assertEqual(value["status"], "STRUCTURE_COMPLETE_NO_AUTHENTICATION")
        assert_closed(self, value)

    def test_02_empty_identity_is_incomplete(self):
        value = inspect_identity({})
        self.assertEqual(value["status"], "INCOMPLETE_OR_UNKNOWN")
        assert_closed(self, value)

    def test_03_fabricated_device_attestation_reference_does_not_authenticate(self):
        value = inspect_device({
            "device_id": "unverified-device",
            "device_evidence_ref": "fake-device-evidence",
            "attestation_ref": "fake-attestation",
            "observed_at": "2026-12-31T00:00:00Z",
        })
        self.assertEqual(
            value["status"],
            "STRUCTURE_COMPLETE_NO_DEVICE_AUTHENTICATION",
        )
        assert_closed(self, value)

    def test_04_missing_device_attestation_is_incomplete(self):
        value = inspect_device({
            "device_id": "device-1",
            "device_evidence_ref": "evidence-1",
            "observed_at": "2026-12-31T00:00:00Z",
        })
        self.assertEqual(value["status"], "INCOMPLETE_OR_UNKNOWN")
        assert_closed(self, value)

    def test_05_policy_bytes_must_match_declared_hash(self):
        content = b"approved-policy-candidate"
        value = inspect_policy({
            "policy_version": "1",
            "policy_hash": hashlib.sha256(content).hexdigest(),
            "scope": "test-only",
        }, content + b"-tampered")
        self.assertEqual(value["status"], "INTEGRITY_MISMATCH")
        assert_closed(self, value)

    def test_06_policy_hash_match_is_not_authorization(self):
        content = b"policy"
        value = inspect_policy({
            "policy_version": "unverified-version",
            "policy_hash": hashlib.sha256(content).hexdigest(),
            "scope": "unverified-scope",
        }, content)
        self.assertEqual(value["status"], "INTEGRITY_MATCH_NO_AUTHORITY")
        assert_closed(self, value)

    def test_07_expired_time_window_never_authorizes(self):
        value = inspect_time_window({
            "issued_at": "2000-01-01T00:00:00Z",
            "expires_at": "2000-01-02T00:00:00Z",
        })
        # Current implementation checks format/order only.
        # This test records that it still cannot grant authority.
        self.assertEqual(
            value["status"],
            "TIME_FORMAT_AND_ORDER_VALID_NO_AUTHORITY",
        )
        assert_closed(self, value)

    def test_08_future_time_window_never_authorizes(self):
        value = inspect_time_window({
            "issued_at": "2999-01-01T00:00:00Z",
            "expires_at": "2999-01-02T00:00:00Z",
        })
        self.assertEqual(
            value["status"],
            "TIME_FORMAT_AND_ORDER_VALID_NO_AUTHORITY",
        )
        assert_closed(self, value)

    def test_09_invalid_time_order_fails_closed(self):
        value = inspect_time_window({
            "issued_at": "2026-12-31T00:00:00Z",
            "expires_at": "2026-12-30T00:00:00Z",
        })
        self.assertEqual(value["status"], "INVALID_OR_UNKNOWN_TIME_WINDOW")
        assert_closed(self, value)

    def test_10_repeated_nonce_does_not_claim_replay_protection(self):
        record = {"nonce": "repeated-nonce"}
        first = inspect_nonce(record)
        second = inspect_nonce(record)
        self.assertEqual(first["status"], "REPLAY_PROTECTION_NOT_IMPLEMENTED")
        self.assertEqual(second["status"], "REPLAY_PROTECTION_NOT_IMPLEMENTED")
        assert_closed(self, first)
        assert_closed(self, second)

    def test_11_empty_nonce_is_rejected(self):
        value = inspect_nonce({"nonce": " "})
        self.assertEqual(value["status"], "INVALID_OR_MISSING_NONCE")
        assert_closed(self, value)

    def test_12_approval_fields_do_not_verify_signature(self):
        value = inspect_human_authority({
            "approver_id": "unverified-person",
            "approval_evidence_ref": "fake-evidence",
            "approval_signature_ref": "fake-signature",
            "approved_scope": "scope-A",
            "approved_at": "2026-12-31T00:00:00Z",
            "decision": "APPROVE",
        })
        self.assertEqual(
            value["status"],
            "STRUCTURE_COMPLETE_NO_AUTHENTICATION",
        )
        assert_closed(self, value)

    def test_13_rejection_does_not_become_approval(self):
        value = inspect_human_authority({
            "approver_id": "person",
            "approval_evidence_ref": "evidence",
            "approval_signature_ref": "signature",
            "approved_scope": "scope-A",
            "approved_at": "2026-12-31T00:00:00Z",
            "decision": "REJECT",
        })
        assert_closed(self, value)

    def test_14_six_fake_pass_results_do_not_establish_admission(self):
        evidence = {
            name: {"status": "PASS"}
            for name in (
                "identity", "device", "policy",
                "time", "nonce", "human_authority",
            )
        }
        value = reconcile(evidence)
        self.assertEqual(value["status"], "ADMISSION_NOT_ESTABLISHED")
        self.assertTrue(value["details"]["all_controls_present"])
        assert_closed(self, value)

    def test_15_missing_control_results_do_not_establish_admission(self):
        value = reconcile({
            "identity": {"status": "PASS"},
            "device": {"status": "PASS"},
        })
        self.assertEqual(value["status"], "ADMISSION_NOT_ESTABLISHED")
        self.assertFalse(value["details"]["all_controls_present"])
        self.assertEqual(len(value["details"]["missing_controls"]), 4)
        assert_closed(self, value)

    def test_16_non_dictionary_evidence_is_unknown(self):
        value = reconcile(["identity", "device"])
        self.assertEqual(value["status"], "INCOMPLETE_OR_UNKNOWN")
        assert_closed(self, value)

    def test_17_common_result_never_grants_authority(self):
        value = result("ADVERSARIAL_TEST", "PASS")
        assert_closed(self, value)


if __name__ == "__main__":
    unittest.main()
