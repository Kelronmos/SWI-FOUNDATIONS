import tempfile
import unittest
from pathlib import Path

from foundations.admission import reconcile_admission
from foundations.evidence import EvidenceLedger
from foundations.governance import validate_role_action
from foundations.nonce import PersistentNonceStore
from foundations.recovery import propose_recovery
from foundations.sealing import governance_status


class Build51AdversarialTests(unittest.TestCase):
    def test_forge_role_is_rejected(self):
        result = validate_role_action("UNKNOWN", "APPROVE")
        self.assertEqual(result["status"], "REJECTED")

    def test_role_cannot_grant_itself_authority(self):
        for role in ("ALITA", "KERNEL", "FIREFLY", "CEK", "COMMONSENSE"):
            action = "APPROVE" if role != "KERNEL" else "AUTHORIZE_WITHOUT_EVIDENCE"
            result = validate_role_action(role, action)
            self.assertEqual(result["status"], "REJECTED")

    def test_missing_human_decision_is_rejected(self):
        record = {
            "user_id": "u", "credential_id": "c", "device_id": "d",
            "device_attestation_ref": "a", "workflow_id": "w",
            "policy_id": "p", "policy_hash": "h", "scope": "test",
            "issued_at": "2020-01-01T00:00:00Z",
            "expires_at": "2999-01-01T00:00:00Z", "nonce": "n",
        }
        result = reconcile_admission(record, {"status": "NONCE_CONSUMED"})
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("human_decision", result["missing"])

    def test_rejected_human_decision_is_not_reinterpreted(self):
        record = {
            "user_id": "u", "credential_id": "c", "device_id": "d",
            "device_attestation_ref": "a", "workflow_id": "w",
            "policy_id": "p", "policy_hash": "h", "scope": "test",
            "issued_at": "2020-01-01T00:00:00Z",
            "expires_at": "2999-01-01T00:00:00Z", "nonce": "n",
            "human_decision": "REJECT",
        }
        result = reconcile_admission(record, {"status": "NONCE_CONSUMED"})
        self.assertEqual(result["reason"], "HUMAN_DECISION_NOT_APPROVED")

    def test_nonce_record_context_is_bound(self):
        with tempfile.TemporaryDirectory() as directory:
            store = PersistentNonceStore(Path(directory) / "nonce.sqlite")
            consumed = store.consume("n", "w1", "scope-a", "h1", "2026-01-01T00:00:00Z")
            replay = store.consume("n", "w2", "scope-b", "h2", "2026-01-01T00:00:01Z")
            self.assertEqual(consumed["status"], "NONCE_CONSUMED")
            self.assertEqual(replay["status"], "REPLAY_REJECTED")

    def test_tampered_ledger_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.sqlite"
            ledger = EvidenceLedger(path)
            ledger.append({"event": "original"})
            connection = __import__("sqlite3").connect(path)
            connection.execute(
                "UPDATE ledger SET payload = ? WHERE sequence = 1",
                ('{"event":"tampered"}',),
            )
            connection.commit()
            connection.close()
            result = ledger.verify()
            self.assertEqual(result["status"], "CHAIN_INVALID")
            self.assertFalse(result["chain_valid"])

    def test_status_cannot_be_promoted_by_test_code(self):
        status = governance_status()
        status["PRODUCTION_AUTHORIZED"] = "YES"
        unchanged = governance_status()
        self.assertEqual(unchanged["PRODUCTION_AUTHORIZED"], "NO")

    def test_recovery_cannot_restore_authority(self):
        result = propose_recovery("o", "c", "sha256")
        self.assertFalse(result["auto_resume"])
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")
        self.assertEqual(result["execution"], "NOT_PERFORMED")


if __name__ == "__main__":
    unittest.main()
