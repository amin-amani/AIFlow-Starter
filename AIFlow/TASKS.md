# Tasks

## T-019 — Strengthen Git and delivery guidance

- Status: Review
- Base: `main` at `81f68ddcf46f5d4d8f46720a5dda6140fb17413d`.
- Actual checkout: `main` in an isolated clone.
- Recommended branch: `docs/t-019-git-and-delivery-policy` (proposal only).
- Scope: protect published history, clarify before/after checks, and update authoritative docs in the same patch.
- Acceptance: documentation only; the delivery ZIP passes strict preflight on the pinned base.

States: Backlog → In progress → Review → Done. Use Blocked when waiting on a dependency.

Append entries from templates/task.md below. Start with T-001.

## T-001 — Delivery preflight
- Status: Done
- Scope: CLI, installer, documentation and tests.
- Acceptance criteria: check Git patches and ZIPs without applying them.
- Evidence / blockers: seven delivery tests passed at fb31b87.

## T-002 — Simple GitHub updater
- Status: Review
- Scope: refresh the CLI and delivery validator from main.
- Acceptance criteria: preserve project memory and reject dirty tool files.
- Evidence / blockers: no-change check passed; real upgrades still need testing.

## T-003 — Cross-platform CI
- Status: Done
- Scope: GitHub Actions for push and pull requests targeting main.
- Acceptance criteria: pass on Ubuntu, Windows and macOS.
- Evidence / blockers: AIFlow CI run 1 passed on fb31b87.

## T-004 — Environment doctor
- Status: Backlog
- Acceptance criteria: report missing dependencies without installing them.

## T-005 — GitNexus integration
- Status: Backlog
- Acceptance criteria: optional code analysis without modifying project rules.

## T-006 — Task-aware context
- Status: Backlog
- Acceptance criteria: generate context for one selected task.

## T-007 — Graphify integration
- Status: Backlog
- Acceptance criteria: optional knowledge queries without requiring Graphify for core commands.

## T-011 — Read-only release discovery
- Status: Done
- Scope: check-update CLI, helper, updater file list, documentation and CI.
- Acceptance criteria: compare stable release metadata with local versions including -dev; handle errors without installing or editing files.
- Evidence / blockers: 50 offline cases and one live comparison passed locally. Merged via PR #4 at 5451a21; CI run 50546708366 passed on Ubuntu, Windows and macOS.

## T-010 — Installed version tracking
- Status: Done
- Scope: Offline version command, tool marker, updater file list, docs and CI tests.
- Acceptance criteria: report the installed tool version and effective task settings; handle missing metadata without writing; reject invalid metadata.
- Evidence / blockers: merged via PR #3 at 434c4df. CI run 50545304804 passed on Ubuntu, Windows and macOS.

## T-009 — Configurable delivery task IDs
- Status: Done
- Scope: Starter ZIP validator, installed usage guide and offline CI fixtures.
- Acceptance criteria: preserve T-001 defaults; allow MM-005 via project settings; reject mismatches and malformed settings; check status in the matching section.
- Evidence / blockers: merged via PR #2 at 59c9718. CI run 50544049355 passed on Ubuntu, Windows and macOS.

## T-008 — Prepare v0.1.0
- Status: Review
- Scope: README, CI badge, task ledger and handoff.
- Acceptance criteria: verify delivery, then publish the reviewed commit as v0.1.0.
- Evidence / blockers: confirm CI on the final commit before tagging.

## T-012 — Clarify handoff ownership and reconciliation
- Status: Done
- Delivery: folded into T-013; do not apply the standalone patch.
- Scope: Starter workflow and memory only; no tooling changes.
- Acceptance criteria: require same-patch handoffs, read-only resume and verified reconciliation in the next approved patch, including projects without hosted CI.
- Evidence / blockers: merged with T-013 via PR #5 at 338ea70; CI run 50856442400 passed.

## T-013 — Track task branches in AIFlow deliveries
- Status: Done
- Base branch / SHA: main at 6f40b6cb77e39b6e90ac0d397b8818f2ef46fd92
- Actual checkout branch: main (isolated clone)
- Recommended branch (proposal only): feature/t-013-branch-conventions
- Scope: combine T-012 with branch guidance, templates and optional ZIP checks.
- Acceptance criteria: accept legacy ZIPs and configured IDs; reject malformed or mismatched suggestions without switching branches.
- Evidence / blockers: merged via PR #5 at 338ea70; CI run 50856442400 passed.

## T-014 — Define Review and Done by target-branch merge
- Status: Done
- Base branch / SHA: main at 338ea70
- Actual checkout branch: detached HEAD (isolated clone)
- Recommended branch (proposal only): docs/t-014-task-status
- Scope: Workflow and delivery records.
- Acceptance criteria: keep unmerged feature-branch work in Review; treat a verified target-branch merge as Done without separate post-merge approval or feature-branch deletion.
- Evidence / blockers: merged into main via PR #6 at c162012.

## T-015 — Guided ZIP delivery to a new origin branch
- Status: Review
- Base branch / SHA: main at c162012e10e58304ed20494a03ad3f66802e6160
- Actual checkout branch: main (isolated clone)
- Recommended branch (proposal only): feature/t-015-guided-delivery
- Scope: optional CLI, documentation, offline tests and CI invocation.
- Acceptance criteria: check clean matching base and package; require confirmation before creating, applying, committing and pushing a new task branch. No project tests, PR or merge in the command. Preserve read-only validation.
- Evidence: merged into main via PR #7 at `80ae8f7bcd36da9b926f36eb4d1bd19a671e35a9`; feature branch no longer present on origin.

## T-016 — Delivery diagnostics and canonical ZIP handoff

- Status: Review
- Base branch / SHA: main / `80ae8f7bcd36da9b926f36eb4d1bd19a671e35a9`.
- Actual checkout branch: main in a disposable clone.
- Recommended branch (proposal only): feature/t-016-delivery-diagnostics.
- Scope: strict offline preflight, Bash delivery entry point adapted from MicroMosaic, legacy validation compatibility, ZIP-only handoff, guided delivery diagnostics, policy migration preview, and regression tests.
- Evidence / blockers: see delivery REPORT.md for test counts and the read-only MicroMosaic reproduction. Hosted CI and native Windows are unverified; MicroMosaic migration is separate.

## T-017 — Windows Bash CI

- Status: Review
- Base branch / SHA: main / `14f6f94986bb333f5ad42e547f5a352aed7815b9`
- Actual checkout branch: bugfix/t-017-windows-bash-ci
- Recommended branch (proposal only): bugfix/t-017-windows-bash-ci
- Scope: make the guided delivery Bash entry-point integration test use a working Bash implementation on Windows instead of the WSL launcher.
- Acceptance criteria: Windows CI reaches and passes the Bash entry-point scenario; Ubuntu and macOS CI remain green.
- Evidence / blockers: run 51815744709 failed because PATH resolved `bash` to WSL. Linux delivery and migration Bash scenarios pass with a shared Git for Windows/POSIX Bash selector; native Windows and hosted CI verification remain pending.
