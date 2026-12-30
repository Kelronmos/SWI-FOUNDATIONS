# SWI Build 5.1 Defect Register

| ID | Revision | Defect | Impact | Disposition |
|---|---|---|---|---|
| DEF-001 | 1002a6e42da51b5590bffab6758ea32b0fb83dc6 | `foundations/authority/admission.py` has invalid Python indentation | Original module cannot compile | Preserved; candidate repair required |
| DEF-002 | 1002a6e42da51b5590bffab6758ea32b0fb83dc6 | `tests/test_admission.py` has invalid Python indentation | Admission test suite cannot import | Preserved; candidate repair required |
| DEF-003 | 1002a6e42da51b5590bffab6758ea32b0fb83dc6 | No persistent nonce implementation | Replay protection is not established | Open |
| DEF-004 | 1002a6e42da51b5590bffab6758ea32b0fb83dc6 | No cryptographic identity or trust-chain implementation | Human authority is not established | Open blocker |
| DEF-005 | 1002a6e42da51b5590bffab6758ea32b0fb83dc6 | No independent review evidence | Independent review remains pending | Open blocker |
