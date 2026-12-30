"""Separate construction, review, proof, sealing and production gates."""

STATUSES = (
    "CONSTRUCTION_COMPLETE",
    "TESTS_PASS",
    "INDEPENDENT_REVIEW_COMPLETE",
    "PROVEN",
    "SEALED",
    "PRODUCTION_AUTHORIZED",
    "LIVE_SIM_AUTHORIZED",
)


def governance_status() -> dict:
    return {
        "AUTHENTICATION": "NOT_ESTABLISHED",
        "AUTHORIZATION": "NOT_ESTABLISHED",
        "PROVEN": "NOT_ESTABLISHED",
        "SEALED": "NO",
        "PRODUCTION_AUTHORIZED": "NO",
        "LIVE_SIM_OPERATION": "NOT_AUTHORIZED",
    }
