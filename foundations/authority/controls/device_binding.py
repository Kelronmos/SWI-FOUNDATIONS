from .common import result

REQUIRED = (
    "device_id",
    "device_evidence_ref",
    "attestation_ref",
    "observed_at",
)

def inspect_device(record):
    if not isinstance(record, dict):
        return result("DEVICE_BINDING", "INCOMPLETE_OR_UNKNOWN")

    missing = [
        key for key in REQUIRED
        if not isinstance(record.get(key), str)
        or not record[key].strip()
    ]

    status = (
        "STRUCTURE_COMPLETE_NO_DEVICE_AUTHENTICATION"
        if not missing
        else "INCOMPLETE_OR_UNKNOWN"
    )

    return result(
        "DEVICE_BINDING",
        status,
        {"missing_fields": missing},
    )
