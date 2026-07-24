---
name: 03-git-create-pr
description: Open a GitHub pull request for the current (or a named) branch — summarizes the commits, drafts a title/body, and creates the PR via the GitHub MCP server. Use when the user asks to "create a PR", "open a pull request", "PR this branch", or "push and create a PR".
---

# Create a pull request

Open a pull request for work already committed on a branch, using the GitHub
MCP server tools (`mcp__github__*`) on `thiennd2712/crash_course_ai_sdd`. This skill only
opens the PR — it never merges (`05-git-merge-pr`) or reviews (`04-git-review-pr`).

## Preflight

Confirm the `github` MCP server is connected (its `mcp__github__*` tools are
available). If not, `GITHUB_MCP_BOT_TOK` is probably unset — tell the user to
set it and restart Claude Code (check with `/mcp`). All calls take
`owner: thiennd2712`, `repo: crash_course_ai_sdd`.

## Steps

1. **Identify the branch and base.** Default head = `git branch --show-current`.
   Default base = `main`, unless the branch is stacked on a feature branch
   (e.g. a task branch created by `git-work-tree` off a spec's feature branch)
   — in that case the base is that feature branch. If unclear, ask.

2. **Ensure the branch is pushed.** `git status --short` must be clean (no
   uncommitted work); if the branch has no upstream or is behind, push it:
   `git push -u origin <branch>`. Never force-push here.

3. **Check for an existing open PR first** — avoid duplicates:
   `mcp__github__list_pull_requests` with `state: "open"` and
   `head: "thiennd2712:<branch>"`. If one exists, report its URL instead of
   creating a second.

4. **Gather the change summary.** `git log <base>..<branch> --oneline` for the
   commit list, and `git diff <base>...<branch> --stat` for the shape of the
   diff. Use ALL commits on the branch, not just the latest.

5. **Draft title and body.**
   - Title: short (< 70 chars), imperative, matching the repo's commit style.
   - Body: a `## Summary` (bullet points, focus on *why*) and, when the
     branch's work is verifiable (tests, typecheck, smoke), a `## Test plan`
     checklist of what was actually run — don't invent unverified claims.
   - If the branch is part of a spec (`.kiro/specs/<feature>/`), reference the
     task number(s) and requirement IDs it satisfies, and link the source
     issue if `requirements.md` names one (e.g. "Part of #8").
   - If the branch is one of a pair created by `git-work-tree`, note the
     sibling branch/PR and any merge-order dependency.

6. **Create the PR** with `mcp__github__create_pull_request`:
   `owner: thiennd2712`, `repo: crash_course_ai_sdd`, `title`, `head: <branch>`,
   `base: <base>`, `body`. Use `draft: true` only if the user asked for a draft.

7. **Report** the PR URL and number, and remind the user of next steps
   (`04-git-review-pr`, then `05-git-merge-pr`).

## Notes

- This skill drafts the summary from git history and the spec, not from
  memory of the conversation — read the actual diff/log before writing the
  body, since claims in the PR description should be verifiable by a reviewer.
- Creating a PR is outward-facing (visible to collaborators, may trigger CI).
  Show the drafted title/body before calling `mcp__github__create_pull_request`
  and proceed only once the user has seen it, unless they've already told you
  to create PRs without asking each time.
