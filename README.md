# AIFlow Starter

Portable project memory for humans and coding agents. No server, API keys, account or model SDK required. The Markdown workflow works without the CLI.

## Install

For a new repository, use this directory as the root. For an existing repository, run `python3 /path/to/AIFlow-Starter/install.py /path/to/repo`. Copies AIFlow/, AGENTS.md and commit_template.txt only. Existing files are skipped, never merged. If AGENTS.md exists, manually merge the bootstrap with your rules. If AIFlow/ exists, installation stops: compare manually instead of resetting memory. This README and installer stay outside the destination.

Fill in AIFlow/PROJECT.md. Review with `git status --short` and inspect new files before staging. Publish the reviewed files yourself for other agents to see. See [usage](AIFlow/README.md).

## Start a chat

```text
Repository: <URL>
Branch: <optional>
Read AGENTS.md and follow AIFlow. Task: <request and acceptance criteria>
Return a Git patch and proposed commit message. Do not commit or push.
```

Remote access depends on the agent. Unpublished edits are not available through a URL. For offline use provide a reviewed export instead.
