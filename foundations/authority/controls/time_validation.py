from datetime import datetime

from .common import result

def inspect_time_window(record):
    if not isinstance(record, dict):
        return result("TIME_VALIDATION", "INCOMPLETE_OR_UNKNOWN")

    try:
        issued = datetime.fromisoformat(
            record["issued_at"].replace("Z", "+00:00")
        )
        expires = datetime.fromisoformat(
            record["expires_at"].replace("Z", "+00:00")
        )

        if issued.tzinfo is None or expires.tzinfo is None:
            raise ValueError("Timezone required")

        if issued >= expires:
            raise ValueError("Invalid time ordering")

    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        return result(
            "TIME_VALIDATION",
            "INVALID_OR_UNKNOWN_TIME_WINDOW",
            {"reason": str(exc)},
        )

    return result(
        "TIME_VALIDATION",
        "TIME_FORMAT_AND_ORDER_VALID_NO_AUTHORITY",
    )
