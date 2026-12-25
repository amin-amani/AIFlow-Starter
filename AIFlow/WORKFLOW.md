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

The canonical contract is implemented by `AIFlow/bin/contract.py`. Run `python3 AIFlow/bin/aiflow suggest T-016 feature delivery-diagnostics main` for a deterministic, offline example: `feature/t-016-delivery-diagnostics`. Use the configured uppercase prefix and at least the configured number of ASCII digits. Keep leading zeros and the exact ID across ledger, handoff and manifest. A phase is title/slug prose, never part of the ID. Branch types match `[a-z][a-z0-9]*`; the slug uses lowercase ASCII words/digits separated by single hyphens. Branches must be ref-safe, at most 255 characters and distinct from the base. A proposal is not an existing branch; the command neither checks out nor creates one.

Record the verified base branch and full SHA, actual checkout branch (or detached HEAD), and recommendation separately. Strict ZIPs require all three manifest fields `base_branch`, `base_commit`, `recommended_branch`; `validate` remains available for legacy packages. Use exactly one `## T-016 — Title` ledger heading with `Status: Review` or `Status: Blocked`; place annotations on separate lines and use level-three headings for phases. In the handoff put `Task: T-016` and matching `Status: Review` (or `Blocked`) on separate lines.

## Work

Use an existing task or allocate the next configured numeric ID in TASKS.md using templates/task.md. Record acceptance criteria, scope and status. Run relevant baseline checks where possible. Keep changes minimal. Run the same checks afterwards plus targeted checks and `git diff --check`. For bug fixes and behavior changes, run the same targeted reproduction or verification on the pinned base and the changed tree when feasible. Record the command and both observed results in `REPORT.md`; if either run is infeasible, record why and what was checked instead. For documentation-only changes, use relevant documentation checks; a full test suite is not required unless project policy requires it. Never report a skipped check as passed. Do not run untrusted scripts or destructive commands. Keep secrets and personal information out of memory.

## Deliver

The agent performing the task owns the handoff, even without an explicit `handoff` request. Set the current task to Review or Blocked in `TASKS.md`, preserve unresolved items and replace `HANDOFF.md` using `templates/handoff.md`. Include both memory updates and any affected project documentation in the same patch as the task changes. When CLI behavior, installation, delivery, or a documented technical decision changes, update its authoritative documentation in that patch. Link to the authoritative source from other documents rather than duplicating the rule. A delivery missing required updates is incomplete.

Record actual before/after results, skipped checks, limitations and the next step. Never predict a commit, merge or CI result. Provide a proposed message using the owner's template.

In an isolated checkout with a clean starting commit, use `git diff --binary HEAD -- <task paths>` for tracked files. Include new files via `git diff --no-index --binary -- /dev/null <relative-path>` (exit 1 means differences). Combine only task changes; include memory updates. Verify the final ZIP using `python3 AIFlow/bin/aiflow preflight /outside/T-016.zip` and `git apply --check` in a separate clean checkout at the pinned base. For an unborn branch use new-file diffs. Never change the owner's index to prepare delivery. If patch generation is unavailable, say so and provide exact edits. Return one ZIP with exactly `changes.patch`, `REPORT.md`, `COMMIT_MESSAGE.txt`, `manifest.json` at its root. Never include Git history, a repository snapshot, private data, logs or extra attachments in agent delivery. An explicit owner backup/import is a separate workflow, not a delivery or context export.

## Owner

For reviewed packages, owners may use the optional `deliver` command in AIFlow/README.md instead of manually applying, committing and pushing. Only explicit confirmation authorizes these operations. This is not `validate`; keep using manual delivery without a compatible remote or when project policy requires checks before commit.

Review the patch and base. In a clean matching checkout, run `git apply --stat changes.patch`, `git apply --check changes.patch`, then `git apply changes.patch` only if approved. Inspect new files too. Run checks, commit and publish yourself. Run any required checks before merging into the target branch; the merge records acceptance.
