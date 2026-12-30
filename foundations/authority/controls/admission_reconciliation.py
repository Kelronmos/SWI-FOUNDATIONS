from .common import result

REQUIRED_CONTROLS = (
    "identity",
    "device",
    "policy",
    "time",
    "nonce",
    "human_authority",
)

def reconcile(evidence):
    if not isinstance(evidence, dict):
        return result(
            "ADMISSION_RECONCILIATION",
            "INCOMPLETE_OR_UNKNOWN",
        )

    missing = [
        name for name in REQUIRED_CONTROLS
        if name not in evidence
        or not isinstance(evidence[name], dict)
    ]

    # Presence of control results is not proof of their correctness.
    # No admission or authorization is granted by this function.
    return result(
        "ADMISSION_RECONCILIATION",
        "ADMISSION_NOT_ESTABLISHED",
        {
            "missing_controls": missing,
            "all_controls_present": not missing,
        },
    )
