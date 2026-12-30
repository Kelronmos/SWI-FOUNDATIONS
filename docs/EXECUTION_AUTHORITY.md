
Execution Authority

This repository does not issue execution authority.

Future authority decisions must be independently authenticated,
human-authorized, scoped, time-bound, policy-bound and auditable.

No automatic execution, auto-resumption or authority inheritance.

Current state:

- ADMISSION: structural test only
- AUTHORIZATION: NOT_ESTABLISHED
- EXECUTION: NOT_PERFORMED
- PRODUCTION: NOT_AUTHORIZED
  EOF

cat > docs/VERIFICATION_PLAN.md <<'EOF'

Verification Plan

Initial checks:

1. Required evidence fields are present.
2. Missing or unknown values fail closed.
3. Approval must be explicitly represented as true.
4. Structural completeness never produces execution authority.
5. Tests do not execute external repositories or workflows.

Future verification must separately examine provenance, cryptographic
integrity, authentication, replay resistance, policy binding, device
binding, recovery and independent review.

A passing test is not proof of real-world correctness.
