# SWI-FOUNDATIONS agent rules

## Working method

1. Inspect Git revision, branch, status, inventory, tests, defects, and branches.
2. Preserve existing work. Never overwrite original or uncommitted files.
3. Work from a dedicated construction branch and focused commits.
4. Implement one dependency-ordered phase at a time.
5. Run real tests and record source revision and results.
6. Preserve failures and corrected candidates separately.
7. Stop at genuine blockers and continue only on independent construction work.

## Authority boundary

Agents may inspect, implement, test, document, commit, push, and open reviewable PRs.
Agents may not approve, seal, authorize production, authorize live simulation,
generate production keys, or impersonate human decisions.

## Status rules

- A missing or malformed result is NOT_RUN or BLOCKED, never PASS.
- A passing test is not proof or production authorization.
- A valid hash is not authenticity.
- A valid signature is not human authority.
- Recovery never restores authorization automatically.
