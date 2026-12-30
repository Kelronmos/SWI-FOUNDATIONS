"""Separated admission and authorization state machine."""

from datetime import datetime, timezone
from typing import Mapping


ADMISSION_STAGES = (
    "EVIDENCE_COLLECTION",
    "IDENTITY_VERIFICATION",
    "DEVICE_VERIFICATION",
    "POLICY_VERIFICATION",
    "SCOPE_AND_TIME_VERIFICATION",
    "HUMAN_DECISION_VERIFICATION",
    "NONCE_CONSUMPTION",
    "ADMISSION_RECONCILIATION",
)


def parse_utc(value: object) -> datetime | None:
    if not isinstance(value, str) or not value.endswith("Z"):
        return None
    try:
        return datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        return None


def reconcile_admission(record: Mapping[str, object] | None,
                       nonce_result: Mapping[str, object] | None,
                       trusted_time: datetime | None = None) -> dict:
    if not isinstance(record, dict):
        return {"status": "REJECTED", "reason": "MISSING_RECORD",
                "admission": "NOT_ESTABLISHED", "authorization": "NOT_ESTABLISHED",
                "execution": "NOT_PERFORMED"}
    required = (
        "user_id", "credential_id", "device_id", "device_attestation_ref",
        "workflow_id", "policy_id", "policy_hash", "scope",
        "issued_at", "expires_at", "nonce", "human_decision",
    )
    missing = [key for key in required if key not in record or record[key] in (None, "", [])]
    if missing:
        return {"status": "REJECTED", "reason": "MISSING_MANDATORY_EVIDENCE",
                "missing": missing, "admission": "NOT_ESTABLISHED",
                "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}

    if record["human_decision"] not in ("APPROVE", "REJECT"):
        return {"status": "REJECTED", "reason": "INVALID_HUMAN_DECISION",
                "admission": "NOT_ESTABLISHED", "authorization": "NOT_ESTABLISHED",
                "execution": "NOT_PERFORMED"}
    if record["human_decision"] != "APPROVE":
        return {"status": "REJECTED", "reason": "HUMAN_DECISION_NOT_APPROVED",
                "admission": "NOT_ESTABLISHED", "authorization": "NOT_ESTABLISHED",
                "execution": "NOT_PERFORMED"}

    issued = parse_utc(record["issued_at"])
    expires = parse_utc(record["expires_at"])
    if issued is None or expires is None or expires <= issued:
        return {"status": "REJECTED", "reason": "INVALID_TIME_WINDOW",
                "admission": "NOT_ESTABLISHED", "authorization": "NOT_ESTABLISHED",
                "execution": "NOT_PERFORMED"}
    now = trusted_time or datetime.now(timezone.utc)
    if not (issued <= now < expires):
        return {"status": "REJECTED", "reason": "TIME_WINDOW_NOT_CURRENT",
                "admission": "NOT_ESTABLISHED", "authorization": "NOT_ESTABLISHED",
                "execution": "NOT_PERFORMED"}

    if not isinstance(nonce_result, dict) or nonce_result.get("status") != "NONCE_CONSUMED":
        return {"status": "REJECTED", "reason": "NONCE_NOT_CONSUMED",
                "admission": "NOT_ESTABLISHED", "authorization": "NOT_ESTABLISHED",
                "execution": "NOT_PERFORMED"}
    return {"status": "ADMISSION_COMPLETE", "reason": "VALID_ADMISSION_NO_AUTHORIZATION",
            "admission": "ESTABLISHED", "authorization": "NOT_ESTABLISHED",
            "execution": "NOT_PERFORMED"}
