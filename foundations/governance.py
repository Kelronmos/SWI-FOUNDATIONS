"""Core fail-closed governance primitives."""

from dataclasses import dataclass
from typing import Iterable, Mapping


INVARIANTS = (
    "DATA != EVIDENCE",
    "EVIDENCE != ADMISSION",
    "ADMISSION != AUTHORIZATION",
    "AUTHORIZATION != ACTION",
    "MATCH != PERMIT",
    "PERMIT != EXECUTE",
    "TESTED != PROVEN",
    "PROVEN != SEALED",
    "SEALED != PRODUCTION_AUTHORIZED",
    "CI_GREEN != SWI_AUTHORIZED",
)


@dataclass(frozen=True)
class AuthorityRole:
    name: str
    capabilities: frozenset[str]
    prohibited: frozenset[str]


ROLE_REGISTRY = {
    "JOE": AuthorityRole("JOE", frozenset({"VERIFY", "APPROVE", "REJECT", "ESCALATE"}),
                          frozenset({"EXECUTE", "AUTHORIZE_AUTOMATICALLY"})),
    "ALITA": AuthorityRole("ALITA", frozenset({"VERIFY_PRECONDITIONS", "COLLECT_EVIDENCE"}),
                           frozenset({"APPROVE", "EXECUTE_REAL_WORLD"})),
    "KERNEL": AuthorityRole("KERNEL", frozenset({"TRANSITION_STATE"}),
                            frozenset({"AUTHORIZE_WITHOUT_EVIDENCE"})),
    "FIREFLY": AuthorityRole("FIREFLY", frozenset({"NOTIFY"}),
                             frozenset({"ADMIT", "AUTHORIZE", "EXECUTE"})),
    "CEK": AuthorityRole("CEK", frozenset({"RECONCILE_EVIDENCE"}),
                         frozenset({"AUTHORIZE", "EXECUTE"})),
    "COMMONSENSE": AuthorityRole("COMMONSENSE", frozenset({"LESSON", "OBSERVATION"}),
                                 frozenset({"AUTHORIZE", "EXECUTE"})),
}


def require_evidence(context: Mapping[str, object], required: Iterable[str]) -> dict:
    missing = [name for name in required if name not in context or context[name] in (None, "", [])]
    if missing:
        return {
            "status": "BLOCKED",
            "reason": "MISSING_MANDATORY_EVIDENCE",
            "missing": missing,
            "authorization": "NOT_ESTABLISHED",
            "execution": "NOT_PERFORMED",
        }
    return {
        "status": "EVIDENCE_PRESENT",
        "missing": [],
        "authorization": "NOT_ESTABLISHED",
        "execution": "NOT_PERFORMED",
    }


def validate_role_action(role: str, action: str) -> dict:
    if role not in ROLE_REGISTRY:
        return {"status": "REJECTED", "reason": "UNKNOWN_ROLE",
                "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}
    role_definition = ROLE_REGISTRY[role]
    if action in role_definition.prohibited:
        return {"status": "REJECTED", "reason": "ROLE_ESCALATION",
                "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}
    if action not in role_definition.capabilities:
        return {"status": "REJECTED", "reason": "ACTION_NOT_ASSIGNED",
                "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}
    return {"status": "PASS", "reason": "ROLE_ACTION_VALID",
            "authorization": "NOT_ESTABLISHED", "execution": "NOT_PERFORMED"}
