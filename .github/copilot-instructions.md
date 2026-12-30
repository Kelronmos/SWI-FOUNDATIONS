# SWI-FOUNDATIONS engineering instructions

Follow the SWI Build to Last rules and the SWI Build 5.1 Master Engineering Codex.

- Inspect and preserve source before editing. Never use destructive Git operations.
- Keep original implementations and evidence separate from corrected candidates.
- Every change requires a requirement identifier, implementation, tests, source revision,
  evidence record, and an explicit limitation statement.
- Fail closed on missing evidence. UNKNOWN is not FALSE.
- DATA != EVIDENCE != ADMISSION != AUTHORIZATION != ACTION.
- TESTED != PROVEN != SEALED != PRODUCTION_AUTHORIZED.
- Never manufacture identity, human approval, trusted time, device attestation,
  revocation evidence, independent review, sealing, or production authorization.
- Do not let CI, hashes, signatures, or passing tests grant authority.
- Maintain BUILD-STATUS.md, IMPLEMENTATION-PLAN.md,
  REQUIREMENTS-TRACEABILITY.csv, DEFECT-REGISTER.md, DECISION-REGISTER.md,
  and WORK-RESUMPTION.md.
- Continue construction through safe phases. Record exact blockers instead of
  making unsupported completion claims.

Governing principles: **PROOF BEFORE POWER. BUILD TO LAST. SWI IS FOR OUR CHILDREN.**
