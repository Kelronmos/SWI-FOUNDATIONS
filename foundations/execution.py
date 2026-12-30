"""Execution guard. Admission alone never permits execution."""

from typing import Mapping


def authorize_execution(admission_result: Mapping[str, object] | None,
                        human_authorization: Mapping[str, object] | None,
                        preconditions: Mapping[str, object] | None) -> dict:
    if not isinstance(admission_result, dict) or admission_result.get("admission") != "ESTABLISHED":
        return {"status": "REJECTED", "reason": "ADMISSION_NOT_ESTABLISHED",
                "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}
    if not isinstance(human_authorization, dict) or human_authorization.get("decision") != "AUTHORIZE":
        return {"status": "REJECTED", "reason": "EXECUTION_AUTHORIZATION_MISSING",
                "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}
    if not isinstance(preconditions, dict) or preconditions.get("status") != "PASS":
        return {"status": "REJECTED", "reason": "PRECONDITIONS_NOT_MET",
                "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}
    return {"status": "REJECTED", "reason": "REAL_WORLD_EXECUTION_DISABLED",
            "authorization": "ESTABLISHED", "execution": "NOT_PERFORMED"}
