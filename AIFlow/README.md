# AIFlow usage

Fill in PROJECT.md once. Keep TASKS.md as a ledger and HANDOFF.md as a short checkpoint. Follow WORKFLOW.md. The owner controls Git operations.

Optional CLI: Git and Python 3.8+, from repository root:

```sh
python3 AIFlow/bin/aiflow version
python3 AIFlow/bin/aiflow status
python3 AIFlow/bin/aiflow context
python3 AIFlow/bin/aiflow export
python3 AIFlow/bin/aiflow verify -- git diff --check
python3 AIFlow/bin/aiflow check-patch changes.patch
python3 AIFlow/bin/aiflow validate ../T-001.zip
python3 AIFlow/bin/aiflow preflight ../T-001.zip
python3 AIFlow/bin/aiflow suggest T-016 feature delivery-diagnostics main
```

The read-only patch and ZIP commands check applicability and whitespace without applying changes. Include additions to AIFlow/TASKS.md and AIFlow/HANDOFF.md. Common key and .env filenames fail; CLI, installer, AGENTS.md and .github changes prompt review. These heuristics are not a security boundary or a substitute for inspecting renames, secrets, task context and running tests.

## Guided delivery (optional)

For a **trusted ZIP you have already reviewed**, start on its clean, up-to-date base branch. Keep the ZIP outside the checkout. Confirm the configured `origin` is yours. Git 2.23+ and a single matching fetch/push URL are required. No GitHub or CI integration is needed.

```sh
python3 AIFlow/bin/aiflow deliver ../T-001.zip
# Equivalent entry point in Bash / Git Bash:
bash AIFlow/bin/deliver ../T-001.zip
```

The shell entry point delegates to the same Python workflow and preserves its confirmation and diagnostics. Unlike the original MicroMosaic wrapper, it never switches the base branch or pulls before validation. On Windows without Bash, use the Python CLI directly.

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

For new deliveries follow the [canonical format](WORKFLOW.md#task-branches). Run `preflight` against a clean checkout at the pinned SHA; detached HEAD is fine for this read-only check. `deliver` additionally requires the declared base branch and checks origin before prompting. `validate` keeps legacy hunk checks and optional metadata; success there does not imply eligibility for `deliver`. Do not rename an ID to make a package pass: confirm the correct ledger identity first.

ZIP: exactly `changes.patch`, `REPORT.md`, `COMMIT_MESSAGE.txt`, and `manifest.json` at the root. Manifest: `task`, `sha256` (patch hex digest), full `base_commit`, `base_branch`, and `recommended_branch`. Use UTF-8 text, a standard `a/` and `b/` Git diff, and stored or deflated ZIP members (8 MiB input and expanded limit). Hashes detect patch changes, not authorship.

`context` writes Markdown to a temporary directory. `export` creates a separate local context ZIP with no source or history: bootstrap, workflow, project profile, handoff, ledger, commit template and Git status (including filenames). It renders the effective task and branch contract. Review exports before sharing; remove temporary files afterward. `--full` is retired. Use an authorized clone at a pinned full SHA for missing source. Explicit owner backups and imports are independent of agent delivery and export.

## Private diagnostics

`preflight`, `validate`, `check-patch`, and `deliver` print a per-run JSONL path at start and finish. Logs live outside the repo in `aiflow-diagnostics` under `XDG_STATE_HOME` (default `~/.local/state`) on POSIX/Git Bash with POSIX Python, or `LOCALAPPDATA` (default `~/AppData/Local`) with Windows Python. Use a private user profile with its default ACLs on Windows. POSIX requires a private user-owned directory and uses exclusive 0600 files. Records contain UTC, version, stage, outcome and safe recovery guidance, not raw Git output, paths, URLs, patches or commit messages. Stage count bounds each file; regular run logs older than 30 days are pruned on later runs. They are not uploaded or included in exports. Failure to initialize diagnostics prevents delivery; after a partial failure inspect local and remote refs, never assume rollback. EOF or any non-`yes` answer cancels. Non-TTY confirmations retain the existing exact-input behavior; do not automate approval.

## Migrate an existing or pinned install

Use a reviewed Starter revision (not an unreviewed latest branch). Compare the tool files as a set: `aiflow`, `deliver`, `delivery.py`, `contract.py`, `diagnostics.py`, `update_check.py`, `VERSION`, and `update-aiflow.sh`. Keep customizations and install the reviewed combined changes together. The updater does not replace Markdown or config, and an older updater does not know the new modules. Run `python3 AIFlow/bin/aiflow migration-preview` for a read-only diff of known conflicting instructions before sharing context. Review full affected paragraphs, including project-specific files and old prompts; the preview is a heuristic, not a patch to apply blindly. Preserve project rules and historical notes and separate any explicit owner backup policy from agent delivery. Compare AGENTS, workflow, templates and README with the pinned Starter, rerun preview, then run `suggest` and strict `preflight` in a disposable checkout. Do not transplant Starter's publishing wrapper onto a customized fork without review.

`verify` runs the explicitly supplied program at the Git root and returns its exit code. Replace the example with your trusted test command. A whitespace check is not a test suite.
