# Handoff — T-015

- Base branch / SHA: main at c162012e10e58304ed20494a03ad3f66802e6160.
- Actual checkout branch: main (isolated clone).
- Recommended branch (proposal only): feature/t-015-guided-delivery.
- Status and unpublished changes: Review. T-014 merged into main via PR #6 at c162012. No changes published to the owner repository.
- Files and decisions: aiflow and delivery.py implement optional guided ZIP publication. Updated READMEs, workflow, ledger, offline integration test and CI. No changes to existing installation policy. Start on the exact base; no automatic pull or merge.
- Verification before / after: 67 existing offline checks passed before and after. Eight new guided delivery checks passed using a temporary installed project and bare local remote. No hosted CI run for T-015.
- Risks and blockers: review protected tooling and CI. Only use trusted packages. A failure may leave a local branch, index or commit. Check status before retrying.
- Next action: manually review and apply T-015, then check project CI before merging. Use deliver for subsequent tasks.
