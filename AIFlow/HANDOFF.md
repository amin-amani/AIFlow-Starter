# Handoff — T-010

- Branch and base SHA: feature/installed-version from 59c97188a70d05b18a76c95d20df88b715835c48 (T-009 merged via PR #2).
- Status: Review; patch only. v0.2.0-dev is not a release. T-002 remains in review.
- Files: AIFlow/bin/{VERSION,aiflow,delivery.py,update-aiflow.sh}, AIFlow/{README,TASKS,HANDOFF}.md, tests/version_test.py and .github/workflows/tests.yml.
- Decision: ship a local marker via the existing installer and include it in the updater file list. Reuse ZIP task settings for display.
- Verification before / after: 24 delivery cases before and after; 8 new installed version cases and bash syntax passed locally on Linux.
- Risks: old updater scripts omit VERSION. The marker is not proof of file integrity. Hosted CI and live upgrades not tested.
- Next action: review T-010 and run PR CI. Plan update discovery separately; do not update customized projects from main.
