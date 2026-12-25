# Handoff — T-017

- Task: T-017
- Status: Review
- Base branch / SHA: main / `14f6f94986bb333f5ad42e547f5a352aed7815b9`
- Actual checkout branch: bugfix/t-017-windows-bash-ci
- Recommended branch (proposal only): bugfix/t-017-windows-bash-ci
- Unpublished changes: shared Bash executable selection for the guided delivery and migration integration tests.
- Files and decisions: tests/bash_test_helper.py discovers only POSIX Bash or explicit Git for Windows locations, tests/deliver_test.py and tests/migration_test.py use the shared selector, and the WSL launcher is not used on Windows.
- Verification before / after: run 51815744709 failed on windows-latest at the Bash entry-point assertion; targeted Linux delivery and migration tests passed after the shared selector was added.
- Risks and blockers: native Windows cannot be reproduced from this Linux environment; hosted Windows CI is still required to verify Git for Windows candidate paths.
- Next action: review the patch, run the full offline suite, commit and publish only with explicit approval, then rerun hosted CI.
