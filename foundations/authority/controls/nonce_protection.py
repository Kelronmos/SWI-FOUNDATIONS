from .common import result

def inspect_nonce(record):
    if not isinstance(record, dict):
        return result("NONCE_PROTECTION", "INCOMPLETE_OR_UNKNOWN")

    nonce = record.get("nonce")

    if not isinstance(nonce, str) or not nonce.strip():
        return result("NONCE_PROTECTION", "INVALID_OR_MISSING_NONCE")

    # No persistent store, atomic consumption or replay check exists here.
    return result(
        "NONCE_PROTECTION",
        "REPLAY_PROTECTION_NOT_IMPLEMENTED",
    )
