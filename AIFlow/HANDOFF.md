# Handoff — T-013

- Base branch / SHA: main at 6f40b6cb77e39b6e90ac0d397b8818f2ef46fd92.
- Actual checkout branch: main (isolated clone).
- Recommended branch (proposal only): feature/t-013-branch-conventions.
- Status and unpublished changes: Review; combined patch replaces standalone T-012. T-011 merged via PR #4 at 5451a21; CI 50546708366 passed on all three platforms. T-002 and T-008 remain in review.
- Files and decisions: AIFlow workflow, usage, ledger, checkpoint, task and handoff templates, delivery.py and tests/delivery_test.py. Require same-patch handoffs, read-only reconciliation and distinct branch recommendations. Optional ZIP checks preserve legacy deliveries.
- Verification before / after: 50 / 67 offline cases passed on Linux. Fresh install copied workflow, templates and validator and initialized clean memory. No hosted CI for this patch.
- Risks and blockers: branch fields do not prove ancestry or acceptance. Existing installations need manual integration. Pinned upgrades and live upgrade tests remain separate.
- Next action: owner reviews T-012 and T-013 together and confirms acceptance after required checks.
