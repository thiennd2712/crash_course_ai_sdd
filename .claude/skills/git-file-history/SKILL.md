---
name: git-file-history
description: Summarize how a file evolved and why, from local git history (git log --follow, git show). Use when the user asks how a file evolved, for its history, or who changed it and why.
---
# Summarize a file's evolution

Use **local git**, not the GitHub MCP server (`list_commits` can't filter by path). If the path doesn't exist at `HEAD`, try `git log --follow` on it anyway — it works for renamed/deleted files. If it was never committed, say there's no history. Default to the current branch and say so if branch matters. Read-only: no state-changing git commands.

## Steps
1. Skeleton: `git log --follow --reverse --format='%h %ad %an %s' --date=short -- <path>`. Check `--name-status` output for `R` (rename) entries.
2. Why: read full message bodies (`--format='%h%n%B---'`). Merge commits `Merge pull request #N` link to PRs — cite the PR number.
3. Turning points only (creation, rewrites, role changes): `git show <sha> -- <path>`. Skip diffs for trivial commits.

## Output
A narrative, not a log dump:
- **Now** — one sentence on the file's current role.
- **Evolution** — chronological phases ("introduced as X", "reworked to Y because Z"), not one bullet per commit; give the *why* from messages/PRs and cite commits as `` `shortsha` ``.
- **Notable** — renames, reverts, churn hotspots, if any.

Proportionate length: 3 commits → a short paragraph. Never invent intent — if the message doesn't say why, say the motivation isn't recorded.
