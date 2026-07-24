---
name: 05-git-merge-pr
description: Merge a GitHub pull request after it has been approved and checks pass, via the GitHub MCP server. Verifies approval and CI status before merging, then merges and cleans up the branch. Use when the user asks to "merge the PR", "merge after approval", or "land this pull request".
---

# Merge an approved PR

Merge a pull request **only after** it is approved and its checks are green,
using the GitHub MCP server tools (`mcp__github__*`) on `thiennd2712/crash_course_ai_sdd`.

## Preflight

Confirm the `github` MCP server is connected (its `mcp__github__*` tools are
available). If not, `GITHUB_MCP_BOT_TOK` is probably unset — tell the user to
set it and restart Claude Code (check with `/mcp`).

## Steps

1. **Identify the PR.** If the user gave a number, use it. Otherwise find the PR
   for the current branch: `git branch --show-current`, then
   `mcp__github__list_pull_requests` with `state: "open"` and
   `head: "thiennd2712:<branch>"` (the `head` filter takes `owner:branch`).

2. **Verify it's mergeable — do not skip this.** Pull the decision and state:

   - `mcp__github__get_pull_request` — check `draft`, `mergeable`,
     `mergeable_state`
   - `mcp__github__get_pull_request_status` — combined CI status for the head
     commit
   - `mcp__github__get_pull_request_reviews` — **all** reviews in chronological
     order; take each reviewer's most recent review as their standing verdict

   Proceed only if:
   - at least one reviewer's standing verdict is `APPROVED` and no reviewer's
     is `CHANGES_REQUESTED`
   - `draft == false`
   - the combined status is `success` (no `failure`/`pending` checks)
   - `mergeable == true` (not conflicting)

   If any check fails, **stop and report** what's blocking — do not merge.
   Never bypass protections unless the user explicitly instructs it.

3. **Confirm merge strategy.** Default to squash for a clean history. Ask if
   unsure which the repo prefers.

4. **Merge** with `mcp__github__merge_pull_request`:

   - `owner`: `thiennd2712`, `repo`: `crash_course_ai_sdd`, `pull_number`: `<num>`
   - `merge_method`: `squash` (or `merge` / `rebase` if the user prefers)
   - optionally `commit_title` / `commit_message`

5. **Clean up the branch.** The MCP server has no branch-delete tool, so remove
   the merged remote branch with git: `git push origin --delete <branch>`
   (skip if GitHub auto-deletes head branches).

6. **Report** the merge result and resulting commit SHA, and note the branch was
   deleted. If the local checkout is now on the merged branch, suggest
   `git switch main && git pull`.

## Safety

Merging is outward-facing and hard to reverse. Show the user the PR title,
approval state, and check status, and confirm before calling
`mcp__github__merge_pull_request` unless they've already told you to merge
without asking.
