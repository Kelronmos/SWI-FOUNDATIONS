import hashlib
import re

from .common import result

def inspect_policy(record, policy_bytes=None):
    if not isinstance(record, dict):
        return result("POLICY_BINDING", "INCOMPLETE_OR_UNKNOWN")

    required = ("policy_version", "policy_hash", "scope")
    missing = [
        key for key in required
        if not isinstance(record.get(key), str)
        or not record[key].strip()
    ]

    if missing:
        return result(
            "POLICY_BINDING",
            "INCOMPLETE_OR_UNKNOWN",
            {"missing_fields": missing},
        )

    expected = record["policy_hash"].lower()

    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        return result("POLICY_BINDING", "INVALID_HASH_FORMAT")

    if not isinstance(policy_bytes, bytes):
        return result(
            "POLICY_BINDING",
            "POLICY_CONTENT_NOT_SUPPLIED",
        )

    actual = hashlib.sha256(policy_bytes).hexdigest()

    if actual != expected:
        return result(
            "POLICY_BINDING",
            "INTEGRITY_MISMATCH",
            {"expected_hash": expected, "actual_hash": actual},
        )

    return result(
        "POLICY_BINDING",
        "INTEGRITY_MATCH_NO_AUTHORITY",
        {"verified_hash": actual},
    )
