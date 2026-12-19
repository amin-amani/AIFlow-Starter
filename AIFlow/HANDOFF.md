# Handoff — T-011

- Branch and base SHA: feature/check-update from 434c4df0c74b09082629eeb87c29bc4e64fff983 (T-010 merged in PR #3).
- Status: Review; patch only. Keep T-002 in review.
- Files: AIFlow/bin/{aiflow,update_check.py,update-aiflow.sh}, AIFlow/{README,TASKS,HANDOFF}.md, tests/update_check_test.py and .github/workflows/tests.yml.
- Decision: explicit GitHub latest stable metadata check, numeric version ordering with local -dev support. No update installation.
- Verification before / after: 32 offline cases before; 50 after on Linux. Live API returned v0.1.0 behind local v0.2.0-dev. Bash syntax passed.
- Risks: metadata is informational only. Old updater scripts omit the helper. Hosted CI and live upgrades not tested.
- Next action: review T-011 via PR; plan pinned upgrades separately before using an updater on customized installations.
