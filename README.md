# SWI-FOUNDATIONS

**Structured Workflow Intelligence — Governance and Evidence Foundations**

Version: 0.1.0
Initial status: Construction
Production authorization: NO

## Purpose

SWI-FOUNDATIONS establishes a reviewable foundation for governance,
evidence integrity, authority boundaries, enforcement, recovery and
independent verification.

This repository is a construction and research project. Passing tests
does not establish real-world proof, operational readiness or authority.

## Core invariants

- DATA != EVIDENCE != ADMISSION != AUTHORIZATION != ACTION
- UNKNOWN != FALSE
- MATCH != PERMIT != EXECUTE
- TESTED != PROVEN
- PROVEN != SEALED
- SEALED != PRODUCTION_AUTHORIZED
- CI_GREEN != SWI_AUTHORIZED

**Proof Before Power.**

Authority must be explicitly established, scoped and evidenced.
No automatic resumption or inherited authorization is permitted.

## Initial foundation areas

1. Governance and immutable authority boundaries.
2. Evidence structure and provenance.
3. Human authority and admission boundaries.
4. Enforcement and consequence boundaries.
5. Integrity and independent verification.
6. Recovery and continuity.
7. Audit and controlled sealing.

## Initial implementation

The first Python component checks the structure of an evidence record.
It does not authenticate a person, verify a device, consume a nonce,
authorize an operation or execute an action.

## Run tests

```bash
python -m unittest discover -s tests -v

Initial authority position

- PROVEN: NOT_ESTABLISHED
- SEALED: NO
- PRODUCTION_AUTHORIZED: NO
- LIVE_SIM_OPERATION: NOT_AUTHORIZED

These positions cannot be changed by passing this repository's tests.
