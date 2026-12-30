"""Non-destructive recovery candidate registry."""

from typing import Mapping


def propose_recovery(original_id: str, candidate_id: str,
                     evidence_hash: str) -> dict:
    if not all(isinstance(value, str) and value.strip()
               for value in (original_id, candidate_id, evidence_hash)):
        return {"status": "BLOCKED", "reason": "INVALID_RECOVERY_RECORD",
                "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}
    return {
        "status": "RECOVERY_PENDING",
        "reason": "HUMAN_ADMISSION_REQUIRED",
        "original_id": original_id,
        "candidate_id": candidate_id,
        "evidence_hash": evidence_hash,
        "authorization": "NOT_ESTABLISHED",
        "execution": "NOT_PERFORMED",
        "auto_resume": False,
    }
