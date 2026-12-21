# Workflow

## Start

Read the bootstrap and project rules. Check `git status -sb` and `git rev-parse HEAD` (an empty repository has no HEAD commit). Compare the handoff with the checkout; Git determines actual state. Never reset or overwrite unrelated work. If a task overlaps pending edits, agree on a baseline first. For read-only questions do not edit memory.

## Task status

- `Review`: The work is ready for review but has not been merged into its target branch (usually `main`). A commit or push to a feature branch, even with passing CI, does not change this status.
- `Done`: The delivery has been merged into its target branch. The feature branch need not be deleted, and no separate post-merge owner confirmation is required. Enforce any required checks before merging.

## Resume and reconcile

`HANDOFF.md` is a delivery checkpoint, not a live record. On `resume`, verify whether the previous delivery was merged into its target branch. For projects without a merge process, use the project's documented acceptance evidence or explicit owner confirmation. Never infer acceptance from delivery alone.

Report the result without editing files or starting unapproved work. If the merge (or equivalent acceptance for projects without a merge process) is verified, treat the task as Done. Record that status and evidence (PR, commit and CI run when applicable) in `TASKS.md` in the next approved task's patch. No separate sync commit is needed unless the owner requests one. If the merge or equivalent acceptance cannot be verified, preserve the status and report what remains unresolved.

## Task branches

Follow project rules first (see `PROJECT.md`). For Git work, propose a branch when scoping the task. Default: `<type>/<task-id>-<short-description>`, e.g. `feature/t-013-branch-conventions` or `docs/mm-005-user-guide`. Use a lowercase ASCII type starting with a letter, the exact configured ID in lowercase and hyphen-separated lowercase words or digits. Keep the ID's leading zeros. Never create or switch branches in the owner's checkout without permission or while dirty.

Record the verified base branch and SHA, actual checkout branch (or detached HEAD) and recommendation separately in the task and handoff. Recheck on resume. A suggestion is not an existing branch. For non-Git projects mark branch details not applicable.

In ZIP manifests, include `base_branch` when known (short Git name, not `HEAD`, `refs/...` or a leading dash) and `recommended_branch` for a distinct default-format suggestion. Each is optional, printable and at most 255 characters. If local naming differs, document it in the report instead of supplying an incompatible field. Preflight checks syntax and task identity, not ref existence, checkout equality or ancestry. It never changes branches. Legacy ZIPs need neither field.

## Work

Use an existing task or allocate the next T-001 style ID in TASKS.md using templates/task.md. Record acceptance criteria, scope and status. Run relevant baseline checks where possible. Keep changes minimal. Run the same checks afterwards plus targeted checks and `git diff --check`. Never report a skipped check as passed. Do not run untrusted scripts or destructive commands. Keep secrets and personal information out of memory.

## Deliver

The agent performing the task owns the handoff, even without an explicit `handoff` request. Set the current task to Review or Blocked in `TASKS.md`, preserve unresolved items and replace `HANDOFF.md` using `templates/handoff.md`. Include both memory updates and any affected project documentation in the same patch as the task changes. A delivery missing required updates is incomplete.

Record actual before/after results, skipped checks, limitations and the next step. Never predict a commit, merge or CI result. Provide a proposed message using the owner's template.

In an isolated checkout with a clean starting commit, use `git diff --binary HEAD -- <task paths>` for tracked files. Include new files via `git diff --no-index --binary -- /dev/null <relative-path>` (exit 1 means differences). Combine only task changes; include memory updates. Verify with `git apply --check` in a separate clean checkout at the same base. For an unborn branch use new-file diffs. Never change the owner's index to prepare delivery. If patch generation is unavailable, say so and provide exact edits. Do not include Git history unless explicitly requested.

## Owner

For reviewed packages, owners may use the optional `deliver` command in AIFlow/README.md instead of manually applying, committing and pushing. Only explicit confirmation authorizes these operations. This is not `validate`; keep using manual delivery without a compatible remote or when project policy requires checks before commit.

Review the patch and base. In a clean matching checkout, run `git apply --stat changes.patch`, `git apply --check changes.patch`, then `git apply changes.patch` only if approved. Inspect new files too. Run checks, commit and publish yourself. Run any required checks before merging into the target branch; the merge records acceptance.
