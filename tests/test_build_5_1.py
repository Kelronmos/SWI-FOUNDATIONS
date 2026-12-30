import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

from foundations.admission import reconcile_admission
from foundations.evidence import EvidenceLedger
from foundations.execution import authorize_execution
from foundations.governance import require_evidence, validate_role_action
from foundations.nonce import PersistentNonceStore
from foundations.recovery import propose_recovery
from foundations.sealing import governance_status
from foundations.suites import SUITES, suite_registry


class Build51Tests(unittest.TestCase):
    def test_suite_inventory_has_27_suites(self):
        self.assertEqual(len(SUITES), 27)
        self.assertEqual(set(SUITES), {f"S{i:02d}" for i in range(1, 28)})
        registry = suite_registry()
        self.assertTrue(all(item["status"] == "NOT_RUN" for item in registry.values()))

    def test_missing_evidence_blocks(self):
        result = require_evidence({}, ("identity", "policy"))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")
        self.assertEqual(result["execution"], "NOT_PERFORMED")

    def test_role_escalation_is_rejected(self):
        result = validate_role_action("FIREFLY", "AUTHORIZE")
        self.assertEqual(result["reason"], "ROLE_ESCALATION")

    def test_evidence_ledgers_append_and_verify(self):
        with tempfile.TemporaryDirectory() as directory:
            ledger = EvidenceLedger(Path(directory) / "ledger.sqlite")
            first = ledger.append({"event": "created", "source": "test"})
            ledger.append({"event": "failed", "source": "test"})
            verified = ledger.verify()
            self.assertEqual(first["status"], "APPENDED")
            self.assertEqual(verified["status"], "CHAIN_VALID")
            self.assertEqual(verified["count"], 2)

    def test_nonce_store_rejects_replay_after_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nonce.sqlite"
            first = PersistentNonceStore(path)
            consumed = first.consume("nonce-1", "workflow-1", "test", "hash-1", "2026-12-30T00:00:00Z")
            self.assertEqual(consumed["status"], "NONCE_CONSUMED")
            restarted = PersistentNonceStore(path)
            replay = restarted.consume("nonce-1", "workflow-1", "test", "hash-2", "2026-12-30T00:01:00Z")
            self.assertEqual(replay["status"], "REPLAY_REJECTED")

    def test_admission_with_missing_record_is_rejected(self):
        result = reconcile_admission(None, {"status": "NONCE_CONSUMED"})
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(result["admission"], "NOT_ESTABLISHED")
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")
        self.assertEqual(result["execution"], "NOT_PERFORMED")

    def test_admission_success_never_authorizes(self):
        record = {
            "user_id": "u1",
            "credential_id": "c1",
            "device_id": "d1",
            "device_attestation_ref": "a1",
            "workflow_id": "w1",
            "policy_id": "p1",
            "policy_hash": hashlib.sha256(b"policy").hexdigest(),
            "scope": "test",
            "issued_at": "2020-01-01T00:00:00Z",
            "expires_at": "2999-01-01T00:00:00Z",
            "nonce": "n1",
            "human_decision": "APPROVE",
        }
        result = reconcile_admission(
            record,
            {"status": "NONCE_CONSUMED"},
            trusted_time=__import__("datetime").datetime(2026, 1, 1, tzinfo=__import__("datetime").timezone.utc),
        )
        self.assertEqual(result["status"], "ADMISSION_COMPLETE")
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")
        self.assertEqual(result["execution"], "NOT_PERFORMED")

    def test_execution_requires_separate_authorization(self):
        admitted = {"admission": "ESTABLISHED"}
        result = authorize_execution(admitted, None, {"status": "PASS"})
        self.assertEqual(result["status"], "REJECTED")
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")
        self.assertEqual(result["execution"], "NOT_PERFORMED")

    def test_real_world_execution_remains_disabled(self):
        admitted = {"admission": "ESTABLISHED"}
        result = authorize_execution(
            admitted,
            {"decision": "AUTHORIZE"},
            {"status": "PASS"},
        )
        self.assertEqual(result["execution"], "NOT_PERFORMED")

    def test_recovery_never_auto_resumes(self):
        result = propose_recovery("original", "candidate", "hash")
        self.assertEqual(result["status"], "RECOVERY_PENDING")
        self.assertFalse(result["auto_resume"])
        self.assertEqual(result["authorization"], "NOT_ESTABLISHED")

    def test_authority_status_defaults_to_not_established(self):
        status = governance_status()
        self.assertEqual(status["AUTHENTICATION"], "NOT_ESTABLISHED")
        self.assertEqual(status["PROVEN"], "NOT_ESTABLISHED")
        self.assertEqual(status["SEALED"], "NO")
        self.assertEqual(status["PRODUCTION_AUTHORIZED"], "NO")
        self.assertEqual(status["LIVE_SIM_OPERATION"], "NOT_AUTHORIZED")


if __name__ == "__main__":
    unittest.main()
