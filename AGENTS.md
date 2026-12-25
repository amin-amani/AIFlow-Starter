## AIFlow Bootstrap

This repository is the persistent memory of the project. Initialize context from repository files before starting a task. Do not depend on previous chats or model-specific memory.

1. Read this entire AGENTS.md and any applicable directory instructions.
2. Read AIFlow/WORKFLOW.md, AIFlow/HANDOFF.md and AIFlow/TASKS.md in order.
3. Read AIFlow/PROJECT.md and relevant project documentation.
4. Verify the requested branch (otherwise the default), HEAD and working tree. Report missing access and ask only for the minimum missing files.

Use the repository URL when accessible. Respect project-specific rules and existing work. Never upload secrets, change branches in a dirty checkout, or commit, push or merge without explicit authorization.

### Protect Git history

Never rewrite published history to fix a mistake. Use a follow-up commit or `git revert` with the owner's authorization. Force-pushes, branch or tag deletions, and tag moves require separate, explicit authorization for the exact operation and ref. Authorization to commit, push, or merge does not authorize these operations. This does not prohibit an authorized rewrite of unpublished work that you own.

For changes, use the canonical [task and branch contract](AIFlow/WORKFLOW.md#task-branches). Run `python3 AIFlow/bin/aiflow suggest TASK TYPE SLUG BASE` for the configured form. Return only the standard four-file delivery ZIP, never history or extra attachments. Update the ledger and handoff, report actual checks, and preflight the final ZIP in a separate clean checkout at the pinned SHA before calling it ready. If access is missing, ask for access to an authorized clone and the full base SHA, not history archives.
