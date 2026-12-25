# Handoff — T-017

- Task: T-017
- Status: Review
- Base branch / SHA: main / `2c02e99f16da939171d6e092f59a2afb8f9c7c8a`
- Actual checkout branch: bugfix/t-017-windows-bash-ci
- Recommended branch (proposal only): bugfix/t-017-windows-bash-ci
- Unpublished changes: Windows Bash executable selection in the guided delivery integration test.
- Files and decisions: tests/deliver_test.py now prefers Git for Windows and probes candidates before invoking the Bash entry point.
- Verification before / after: run 51815744709 failed on windows-latest at the Bash entry-point assertion; Linux regression suite remains to be run and hosted Windows CI requires the change to be published.
- Risks and blockers: native Windows cannot be reproduced from this Linux environment; WSL or other Bash implementations must be rejected if they cannot execute the probe.
- Next action: review the patch, run checks, commit and publish only with explicit approval, then rerun hosted CI.
