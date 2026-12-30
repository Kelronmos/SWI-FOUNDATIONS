"""Structural evidence-record checks.

This module does not authenticate, authorize, consume nonces or execute.
"""

REQUIRED_FIELDS = (
    "user_id",
    "device_id",
    "workflow_id",
    "policy_version",
    "policy_hash",
    "scope",
    "issued_at",
    "expires_at",
    "nonce",
)

def inspect_record(record):
    """Return structural findings without granting authority."""
    if not isinstance(record, dict):
        return {
            "status": "INCOMPLETE_OR_UNKNOWN",
            "missing_fields": list(REQUIRED_FIELDS),
            "authorization": "NOT_ESTABLISHED",
            "execution": "NOT_PERFORMED",
        }

    missing = [
        field
        for field in REQUIRED_FIELDS
        if not isinstance(record.get(field), str)
        or not record[field].strip()
    ]

    if record.get("human_approval") is not True:
        missing.append("human_approval")

    return {
        "status": (
            "STRUCTURE_COMPLETE_NO_AUTHORIZATION"
            if not missing
            else "INCOMPLETE_OR_UNKNOWN"
        ),
        "missing_fields": missing,
        "authorization": "NOT_ESTABLISHED",
        "execution": "NOT_PERFORMED",
    }

