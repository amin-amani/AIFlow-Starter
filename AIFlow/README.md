# AIFlow usage

Fill in PROJECT.md once. Keep TASKS.md as a ledger and HANDOFF.md as a short checkpoint. Follow WORKFLOW.md. The owner controls Git operations.

Optional CLI: Git and Python 3.8+, from repository root:

```sh
python3 AIFlow/bin/aiflow version
python3 AIFlow/bin/aiflow status
python3 AIFlow/bin/aiflow context
python3 AIFlow/bin/aiflow export
python3 AIFlow/bin/aiflow export --full
python3 AIFlow/bin/aiflow verify -- git diff --check
python3 AIFlow/bin/aiflow check-patch changes.patch
python3 AIFlow/bin/aiflow validate T-001.zip
```

Both preflight commands check applicability and whitespace without applying changes. Include additions to AIFlow/TASKS.md and AIFlow/HANDOFF.md. Common key and .env filenames fail; CLI, installer, AGENTS.md and .github changes prompt review. These heuristics are not a security boundary or a substitute for inspecting renames, secrets, task context and running tests.

## Guided delivery (optional)

For a **trusted ZIP you have already reviewed**, start on its clean, up-to-date base branch. Keep the ZIP outside the checkout. Confirm the configured `origin` is yours. Git 2.23+ and a single matching fetch/push URL are required. No GitHub or CI integration is needed.

```sh
python3 AIFlow/bin/aiflow deliver ../T-001.zip
```

Unlike `validate`, `deliver` requires `base_branch`, full `base_commit` and `recommended_branch`. It checks local HEAD and the remote base, checks the patch, rejects existing local or remote task branches and prints a summary. It never pulls or silently changes the base. If behind, update the base yourself and recheck the ZIP. An exact `yes` authorizes creating the branch, staging the patch, committing with `COMMIT_MESSAGE.txt` and pushing only a new branch to `origin`. The empty push lease refuses an existing branch, even after a race. Never pipe automatic approval. Git hooks still run. The command does not run project tests, open a PR, or merge. Run required checks separately. On failure, inspect `git status` and `git log -1`; there is no automatic rollback. Use the manual workflow without a suitable remote.

## Installed tool version

`version` reads `AIFlow/bin/VERSION` and effective project task settings locally, without Git or network access. The installer copies this marker with the tools. It describes the Starter tools, not your project or a verified Git revision. Use `vMAJOR.MINOR.PATCH` for releases and append `-dev` for development builds. Update the marker when preparing a release.

The new CLI reports `unknown` if the marker is missing; older CLIs lack this command. Invalid markers or settings return a nonzero exit code. Older update scripts do not copy VERSION: review all tool files together when migrating. The current updater still targets main, not a pinned release.

## Check for updates

Run `python3 AIFlow/bin/aiflow check-update` to compare the local marker with GitHub's latest public stable release of amin-amani/AIFlow-Starter, not main. Only this explicit check requests release metadata (no project data or token). It neither installs files nor runs the updater. Older updater scripts omit update_check.py; review the complete tool set when migrating.

Versions compare numerically: `v0.1.0 < v0.2.0-dev < v0.2.0`. Exit 0 means comparison succeeded, including when an update is available. Exit 1 means comparison failed (missing marker, invalid metadata, network or API error). The request uses a 10-second socket timeout and reads at most 1 MiB plus one byte.

## Optional ZIP branch metadata

For example, a T-013 manifest can add `"base_branch": "main"` and `"recommended_branch": "feature/t-013-branch-conventions"`. See [Task branches](WORKFLOW.md#task-branches) for validation and project overrides. Omit unknown fields rather than using null. Raw patches contain no manifest.

## Project task IDs for ZIP validation

Without configuration, use `T-001` (at least three ASCII digits). To accept IDs such as `MM-005` instead, create `AIFlow/config.json` in the receiving project **before** validation:

```json
{"task_prefix":"MM", "task_digits":3}
```

Both keys are optional. Use an uppercase ASCII letter followed by up to 15 uppercase letters or digits. `task_digits` is a minimum width (integer 1–12). Unknown keys are rejected. Use UTF-8 JSON up to 4 KiB. Review and commit the settings separately; do not store secrets. A ZIP cannot supply its own validation settings.

Use the configured ID in both memory files and the manifest. In TASKS.md include `## MM-005 — Title` and `- Status: Review` or `- Status: Blocked` in the same diff hunk (the bullet is optional). A status line can be unchanged context. Add the ID on a new line in each memory file. Adapt project templates and instructions manually. This does not change raw patch checks or install an updater.

Use a standard Git diff with a/ and b/ prefixes. ZIP: exactly changes.patch, nonempty UTF-8 COMMIT_MESSAGE.txt and REPORT.md, and manifest.json with `task` (e.g. T-001), `sha256` (patch hex digest), and optional `base_commit` (full HEAD hash; omission warns). Add the task ID to both memory files and `- Status: Review` or `- Status: Blocked` to the ledger. Limit: 8 MiB input and expanded; stored or deflated. No extraction or execution of package code. Hashes do not authenticate authors.

`context` writes Markdown to a temporary directory. `export` creates a local ZIP with the bootstrap, workflow, project profile, handoff, tasks, commit template and Git status (including filenames). It does not include source by default. `--full` adds a verified Git bundle of all available refs and a tracked diff vs HEAD, not untracked source, submodule repositories or external LFS objects. History may contain deleted secrets. Review every export before sharing; remove temporary files when finished. No upload is automatic.

`verify` runs the explicitly supplied program at the Git root and returns its exit code. Replace the example with your trusted test command. A whitespace check is not a test suite.
