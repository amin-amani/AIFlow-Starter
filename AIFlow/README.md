# AIFlow usage

Fill in PROJECT.md once. Keep TASKS.md as a ledger and HANDOFF.md as a short checkpoint. Follow WORKFLOW.md. The owner controls Git operations.

Optional CLI: Git and Python 3.8+, from repository root:

```sh
python3 AIFlow/bin/aiflow status
python3 AIFlow/bin/aiflow context
python3 AIFlow/bin/aiflow export
python3 AIFlow/bin/aiflow export --full
python3 AIFlow/bin/aiflow verify -- git diff --check
python3 AIFlow/bin/aiflow check-patch changes.patch
python3 AIFlow/bin/aiflow validate T-001.zip
```

Both preflight commands check applicability and whitespace without applying changes. Include additions to AIFlow/TASKS.md and AIFlow/HANDOFF.md. Common key and .env filenames fail; CLI, installer, AGENTS.md and .github changes prompt review. These heuristics are not a security boundary or a substitute for inspecting renames, secrets, task context and running tests.

Use a standard Git diff with a/ and b/ prefixes. ZIP: exactly changes.patch, nonempty UTF-8 COMMIT_MESSAGE.txt and REPORT.md, and manifest.json with `task` (e.g. T-001), `sha256` (patch hex digest), and optional `base_commit` (full HEAD hash; omission warns). Add the task ID to both memory files and `- Status: Review` or `- Status: Blocked` to the ledger. Limit: 8 MiB input and expanded; stored or deflated. No extraction or execution of package code. Hashes do not authenticate authors.

`context` writes Markdown to a temporary directory. `export` creates a local ZIP with the bootstrap, workflow, project profile, handoff, tasks, commit template and Git status (including filenames). It does not include source by default. `--full` adds a verified Git bundle of all available refs and a tracked diff vs HEAD, not untracked source, submodule repositories or external LFS objects. History may contain deleted secrets. Review every export before sharing; remove temporary files when finished. No upload is automatic.

`verify` runs the explicitly supplied program at the Git root and returns its exit code. Replace the example with your trusted test command. A whitespace check is not a test suite.
