# Workflow

## Start

Read the bootstrap and project rules. Check `git status -sb` and `git rev-parse HEAD` (an empty repository has no HEAD commit). Compare the handoff with the checkout; Git determines actual state. Never reset or overwrite unrelated work. If a task overlaps pending edits, agree on a baseline first. For read-only questions do not edit memory.

## Work

Use an existing task or allocate the next T-001 style ID in TASKS.md using templates/task.md. Record acceptance criteria, scope and status. Run relevant baseline checks where possible. Keep changes minimal. Run the same checks afterwards plus targeted checks and `git diff --check`. Never report a skipped check as passed. Do not run untrusted scripts or destructive commands. Keep secrets and personal information out of memory.

## Deliver

Set status to Review or Blocked. Replace HANDOFF.md using templates/handoff.md. Preserve unresolved items in TASKS.md. Only mark Done after confirmed acceptance. Include files, checks, limitations, next step and a proposed message using the owner's template.

In an isolated checkout with a clean starting commit, use `git diff --binary HEAD -- <task paths>` for tracked files. Include new files via `git diff --no-index --binary -- /dev/null <relative-path>` (exit 1 means differences). Combine only task changes; include memory updates. Verify with `git apply --check` in a separate clean checkout at the same base. For an unborn branch use new-file diffs. Never change the owner's index to prepare delivery. If patch generation is unavailable, say so and provide exact edits. Do not include Git history unless explicitly requested.

## Owner

Review the patch and base. In a clean matching checkout, run `git apply --stat changes.patch`, `git apply --check changes.patch`, then `git apply changes.patch` only if approved. Inspect new files too. Run checks, update status, commit and publish yourself.
