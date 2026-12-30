"""Shared fail-closed result contract."""

def result(control, status, details=None):
    return {
        "control": control,
        "status": status,
        "details": details or {},
        "authentication": "NOT_ESTABLISHED",
        "authorization": "NOT_ESTABLISHED",
        "execution": "NOT_PERFORMED",
        "production_authorized": False,
    }
