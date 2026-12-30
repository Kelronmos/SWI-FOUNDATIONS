
Evidence Model

Evidence records should eventually bind:

- user reference
- device reference
- workflow identity
- policy version and policy hash
- approved scope
- issue and expiry times
- unique nonce
- human approval evidence
- available device/runtime observations
- provenance and integrity metadata

A missing field remains missing. A boolean claim is not independent
verification. Hardware observations do not establish user identity.

This initial repository validates only the presence and basic types of
selected fields. It does not verify their truth or authenticity.
