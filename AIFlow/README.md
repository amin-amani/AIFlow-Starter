# AIFlow usage

Fill in PROJECT.md once. Keep TASKS.md as a ledger and HANDOFF.md as a short checkpoint. Follow WORKFLOW.md. The owner controls Git operations.

Optional CLI: Git and Python 3.8+, from repository root:

```sh
python3 AIFlow/bin/aiflow status
python3 AIFlow/bin/aiflow context
python3 AIFlow/bin/aiflow export
python3 AIFlow/bin/aiflow export --full
python3 AIFlow/bin/aiflow verify -- git diff --check
```

`context` writes Markdown to a temporary directory. `export` creates a local ZIP with the bootstrap, workflow, project profile, handoff, tasks, commit template and Git status (including filenames). It does not include source by default. `--full` adds a verified Git bundle of all available refs and a tracked diff vs HEAD, not untracked source, submodule repositories or external LFS objects. History may contain deleted secrets. Review every export before sharing; remove temporary files when finished. No upload is automatic.

`verify` runs the explicitly supplied program at the Git root and returns its exit code. Replace the example with your trusted test command. A whitespace check is not a test suite.
