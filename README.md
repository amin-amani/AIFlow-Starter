# AIFlow Starter

[![AIFlow CI](https://github.com/amin-amani/AIFlow-Starter/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/amin-amani/AIFlow-Starter/actions/workflows/tests.yml)


https://aiflow-starter--3v1b8nc.gamma.site/

## v0.1.0 overview

Portable project memory for humans and coding agents. No server, API keys, account or model SDK required. The Markdown workflow works without the CLI.

## Install

For a new repository, use this directory as the root. For an existing repository, run `python3 /path/to/AIFlow-Starter/install.py /path/to/repo`. Copies AIFlow/, AGENTS.md and commit_template.txt only. Existing files are skipped, never merged. If AGENTS.md exists, manually merge the bootstrap with your rules. If AIFlow/ exists, installation stops: compare manually instead of resetting memory. This README and installer stay outside the destination.

Fill in AIFlow/PROJECT.md. Review with `git status --short` and inspect new files before staging. Publish the reviewed files yourself for other agents to see. See [usage](AIFlow/README.md).

### Windows x64 without Python

Download the `aiflow-windows-x64` artifact from a successful **Windows executables** Actions run and extract it. From PowerShell, run `./aiflow-install.exe C:/path/to/repo` for a fresh installation. From the project, run `./AIFlow/bin/aiflow.exe status` or `./AIFlow/bin/aiflow.exe preflight ../T-001.zip`. Git for Windows must be on `PATH`; neither Python nor Git Bash is needed for the EXE commands.

For an existing installation matching the same Starter revision, copy `aiflow.exe` into `AIFlow/bin/` after reviewing the change. The Bash updater does not update the EXE: update the existing tool files through the normal migration process and replace the EXE with a matching build. Do not run the installer over an existing `AIFlow/` directory.

## Publish a reviewed ZIP (optional)

On the clean matching base branch, `python3 AIFlow/bin/aiflow deliver ../T-001.zip` checks the ZIP and asks before creating, committing and publishing a new branch to `origin`. See [requirements and recovery](AIFlow/README.md#guided-delivery-optional). Use `preflight` for strict read-only checking; `validate` supports legacy ZIPs.

### Sync `main` before delivery (opt-in)

Run `python3 AIFlow/bin/aiflow deliver-main ../T-001.zip` (or `./AIFlow/bin/aiflow.exe deliver-main ../T-001.zip` on Windows with a matching EXE build). Start with a clean checkout, a local `main` and an `origin` with matching fetch/push URLs. It fetches `origin/main`, switches to local `main` and fast-forwards it before validating the ZIP pinned to that exact `main` commit. If validation fails or you cancel, it does not restore the original checkout. Only an exact `yes` creates, commits and pushes the new branch; it never pushes `main`. Use ordinary `deliver` if you do not want automatic switching or synchronization.

## Verify and update

Run `python3 tests/delivery_test.py` in the Starter checkout. CI also checks the CLI and Bash syntax on Linux, Windows and macOS. On Windows use `py` if needed.

In an installed project, `bash AIFlow/bin/update-aiflow.sh` fetches **current main**, not the tagged release. After confirmation it replaces the listed tool files in `AIFlow/bin/`, not project policy or memory. See [pinned migration](AIFlow/README.md#migrate-an-existing-or-pinned-install). Review committed customizations first; they can be overwritten. Inspect `git status` and `git diff` afterwards. The updater is experimental.

## Start a chat

```text
Repository: <URL>
Base branch and full SHA: <verified base>
Read AGENTS.md and follow AIFlow. Task: <request and acceptance criteria>
Use the configured task ID and `suggest` for the proposed branch.
Return only the standard four-file delivery ZIP after strict preflight at the clean pinned base.
Do not create history archives, commit, push, or merge.
```

Remote access depends on the agent. Unpublished edits are not available through a URL. For offline context use a reviewed export; obtain source from an authorized clone at the pinned SHA.
