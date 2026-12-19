# Tasks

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
- Status: Review
- Scope: check-update CLI, helper, updater file list, documentation and CI.
- Acceptance criteria: compare stable release metadata with local versions including -dev; handle errors without installing or editing files.
- Evidence / blockers: 50 offline cases and one live comparison passed locally. Hosted CI pending.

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
