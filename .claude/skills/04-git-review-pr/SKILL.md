---
name: 04-git-review-pr
description: Review a GitHub pull request by number — summarize what changed and list any concerns — via the GitHub MCP server. Read-only; does not approve, comment, or merge. Use when the user asks to "review PR #N", "look at the PR", "summarize the PR", "what does this PR change", or "any concerns with the PR".
---

# Review a pull request

Given a PR number, report what it changes and flag concerns — using the GitHub
MCP server tools (`mcp__github__*`) on `thiennd2712/crash_course_ai_sdd`. This skill is
**read-only**: it never approves, requests changes, comments, or merges. To
merge after review, hand off to `05-git-merge-pr`.

## Preflight

Confirm the `github` MCP server is connected (its `mcp__github__*` tools are
available). If not, `GITHUB_MCP_BOT_TOK` is probably unset — tell the user to
set it and restart Claude Code (check with `/mcp`). All calls take
`owner: thiennd2712`, `repo: crash_course_ai_sdd`.

## Steps

1. **Fetch the PR** with `mcp__github__get_pull_request` (`pull_number`):
   title, body, author, base/head branches, state, draft flag, mergeability.
   If the body references an issue (`#N`, "closes #N"), fetch it with
   `mcp__github__get_issue` — the review should judge the diff against what
   the issue asked for.

2. **Fetch the diff** with `mcp__github__get_pull_request_files`: filenames,
   additions/deletions, and per-file `patch`. For files where the patch is
   truncated or missing (large files), note that rather than guessing. If the
   branch also exists locally, `git diff main...<head-branch>` is a fine
   supplement for full context.

3. **Fetch existing signals** (both are read-only and cheap):
   - `mcp__github__get_pull_request_status` — CI state (success/failure/pending).
   - `mcp__github__get_pull_request_reviews` — prior approvals or change requests.

4. **Summarize what changed.** Group by purpose, not by file: what the PR
   does, how it does it, and anything it touches beyond its stated scope.
   Lead with a one-sentence gist. Note size (files touched, +/- lines).

5. **List concerns.** Read the patches and call out only what you actually
   see — no boilerplate checklist output. Look for:
   - correctness bugs, missing error handling, edge cases
   - mismatch between the PR's stated intent (title/body/linked issue) and
     what the diff actually does
   - missing or unchanged tests for behavior changes
   - secrets, credentials, or config that shouldn't be committed
   - red CI or unresolved change requests from step 3
   Rank concerns by severity. If there are none, say so plainly — do not
   invent nitpicks to seem thorough.

## Output

- **Gist** — one sentence.
- **What changed** — short grouped summary with file references.
- **Signals** — CI status, existing reviews.
- **Concerns** — ranked list, or "none found".

Do not post the review to GitHub. If the user wants the summary or concerns
posted as a PR comment, that's an explicit follow-up (use
`mcp__github__add_issue_comment`, confirming the draft first).
