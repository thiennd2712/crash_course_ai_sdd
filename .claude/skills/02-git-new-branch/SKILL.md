---
name: 02-git-new-branch
description: Create a new git branch off an up-to-date base (usually main) with a sensible, conventional name. Use when the user asks to "create a branch", "start a new branch", "branch off main", or begin work on a new feature/fix/issue.
---

# Create a new branch

Cut a fresh branch from an up-to-date base so work starts clean.

## Steps

1. **Check the working tree.** Run `git status --short`. If there are uncommitted
   changes, ask the user whether to (a) bring them along onto the new branch
   (default — just create the branch, changes carry over) or (b) stash them first
   (`git stash -u`). Never discard changes.

2. **Pick the base.** Default base is `main` (this repo's default branch). If the
   user named a base, use it.

3. **Refresh the base** without changing their current checkout:
   `git fetch origin`. Branch off the remote tip so it's current:
   `git switch -c <name> origin/<base>`.

4. **Name the branch.** Derive a kebab-case name from the user's description.
   Convention — prefix by intent:
   - `feature/<slug>` — new capability
   - `fix/<slug>` — bug fix
   - `chore/<slug>` — tooling/docs/refactor
   - For an issue, use `<num>-<slug>` or `fix/<num>-<slug>`.
   If the intent is unclear, propose a name and confirm before creating.

5. **Create and report.** After `git switch -c`, confirm with `git status` showing
   the new branch, and tell the user the branch name and its base.

## Push (only if asked)

Set upstream on first push: `git push -u origin <name>`. Don't push unless the
user asks. If the user wants a **remote-only** branch (no local checkout),
create it via the GitHub MCP server instead:
`mcp__github__create_branch` with `owner: thiennd2712`, `repo: crash_course_ai_sdd`,
`branch: <name>`, `from_branch: <base>`.

## Notes

- Use `git switch -c` (not `git checkout -b`) for clarity.
- If `origin/<base>` doesn't exist, fall back to branching from local `<base>`
  after `git pull`, and mention that you did so.
