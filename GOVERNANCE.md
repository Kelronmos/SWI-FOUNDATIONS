
SWI Governance Boundary

Authority separation

- JOE: human verification, approval, rejection and escalation.
- ALITA: execution preconditions and integrity safeguards.
- KERNEL: governed state transitions.
- Firefly: alerts only; cannot authorize.
- CEK: evidence reconciliation only.
- Commonsense: lessons and memory; cannot authorize.

Non-equivalence

Evidence is not admission. Admission is not authorization.
Authorization is not execution.

A structurally complete record is not proof that its claims are true.

Fail-closed principles

Missing, ambiguous, expired or unavailable evidence must not be
silently interpreted as valid.

Hardware and runtime observations may support device-state assessment.
They do not independently establish user identity or permission.

Recovery

Preserve original evidence and corrupt artifacts. Isolate and escalate
integrity failures. Recovery must not silently restore authorization,
overwrite evidence or bypass governance.

Construction boundary

This repository's initial code is a structural test fixture only.
It is not a production authorization engine.
