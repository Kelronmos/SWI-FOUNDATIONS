from .common import result

REQUIRED = (
    "user_id",
    "identity_evidence_ref",
    "verification_method",
    "verifier_id",
    "verified_at",
)

def inspect_identity(record):
    if not isinstance(record, dict):
        return result("IDENTITY_BINDING", "INCOMPLETE_OR_UNKNOWN")

    missing = [
        key for key in REQUIRED
        if not isinstance(record.get(key), str)
        or not record[key].strip()
    ]

    status = (
        "STRUCTURE_COMPLETE_NO_AUTHENTICATION"
        if not missing
        else "INCOMPLETE_OR_UNKNOWN"
    )

    return result(
        "IDENTITY_BINDING",
        status,
        {"missing_fields": missing},
    )
