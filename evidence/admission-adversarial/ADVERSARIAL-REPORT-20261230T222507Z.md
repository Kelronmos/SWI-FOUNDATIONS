# SWI Admission Adversarial Examination

- Created UTC: 2026-12-30T22:25:08.278903+00:00
- Base commit: `6a43c9541c2cbb41677731c765fb210d7f551e4f`
- Construction branch: `construction/admission-adversarial-v1-20261231`
- Test result: PASS
- Tests passed: 36
- Tests failed: 0
- Pytest return code: 0

## Scope
- admission adversarial tests
- human authority structure
- admission reconciliation
- closed authority invariants
- existing admission control regression
- original admission repair regression

## Preservation
- adversarial_tests_additive: True
- existing_control_tests_preserved: True
- original_admission_tests_preserved: True
- source_modules_modified_by_this_finalization: False

## Known limitations
- Identity authentication is not implemented.
- Device attestation verification is not implemented.
- Trusted current-time and expiry enforcement are not implemented.
- Persistent atomic nonce consumption and replay rejection are not implemented.
- Human signature verification is not implemented.
- Policy authority and applicability verification are not implemented.
- Admission reconciliation does not independently verify control results.
- The tests establish only the tested local behavior.
- Passing tests do not establish proof, sealing, or production authorization.
- The initial import-path collection failure is retained as examination history when its output file is present.

## SHA-256
- `tests/adversarial/test_admission_adversarial.py` — `2579cd49120af722f6464e68e2a48ba6e49f65eb220425c43040a5a83664477b`
- `tests/test_admission_controls.py` — `4dc95055c591d7b65d62a9c57df6685bde92b6aafa094fa68ff896696d5d5042`
- `tests/test_admission.py` — `062642db7987d1c180cbe4945ca00ca9e181b278e7ec7604a0097d3432b7739a`
- `evidence/admission-adversarial/ADVERSARIAL-TEST-OUTPUT-PYTHONPATH-20261230T222347Z.txt` — `380ce664be72f07af19926157907d2b2bf7279120a7552ad57462b21d90c12ab`
- `evidence/admission-adversarial/ADVERSARIAL-TEST-OUTPUT.txt` — `4b7f104a35ee5c5fa93611fa3b87d7fedfb8bc1b0d615d2035b30b5d404a96ab`

## Authority
```text
AUTHENTICATION=NOT_ESTABLISHED
AUTHORIZATION=NOT_ESTABLISHED
EXECUTION=NOT_PERFORMED
PROVEN=NOT_ESTABLISHED
SEALED=NO
PRODUCTION_AUTHORIZED=NO
LIVE_SIM_OPERATION=NOT_AUTHORIZED
```

This report records local test execution and file hashes only.
It is not independent verification or production authorization.
