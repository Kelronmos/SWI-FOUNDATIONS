from .common import result

REQUIRED = (
    "approver_id",
    "approval_evidence_ref",
    "approval_signature_ref",
    "approved_scope",
    "approved_at",
)

def inspect_human_authority(record):
    if not isinstance(record, dict):
        return result("HUMAN_AUTHORITY", "INCOMPLETE_OR_UNKNOWN")

    missing = [
        key for key in REQUIRED
        if not isinstance(record.get(key), str)
        or not record[key].strip()
    ]

    if record.get("decision") not in ("APPROVE", "REJECT", "ESCALATE"):
        missing.append("decision")

    status = (
        "STRUCTURE_COMPLETE_NO_AUTHENTICATION"
        if not missing
        else "INCOMPLETE_OR_UNKNOWN"
    )

    return result(
        "HUMAN_AUTHORITY",
        status,
        {"missing_fields": missing},
    )
