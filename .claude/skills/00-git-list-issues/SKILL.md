---
name: 00-git-list-issues
description: Read GitHub issues — list the backlog (open + "in-testing" issues) as a table, or fetch and summarize a single issue by number — via the GitHub MCP server. Use when the user asks to "list issues", "show open issues", "what's in testing", "show the backlog", "who's working on what", "read issue #N", "show the issue", or "what does the issue say".
---

# Read issues: list the backlog, or a single issue

Read-only view of `thiennd2712/crash_course_ai_sdd` issues, in two modes: **list mode**
(default) shows the backlog — every **open** issue plus any issue labeled
**`in-testing`** — with title and assignee; **single-issue mode** fetches one
issue by number and summarizes it. Uses the GitHub MCP server tools
(`mcp__github__*`).

## Preflight

Confirm the `github` MCP server is connected (its `mcp__github__*` tools are
available). If not, `GITHUB_MCP_BOT_TOK` is probably unset — tell the user to
set it and restart Claude Code (check with `/mcp`).

## Single-issue mode

When the user names one issue ("read issue #8", "what does the issue say"),
fetch it and report — no changes made.

- Use `mcp__github__get_issue` with `owner: thiennd2712`, `repo: crash_course_ai_sdd`,
  and `issue_number`.
- Summarize for the user: title, state, assignees, labels, milestone, and the
  body's substance (for task issues, what is to be done / acceptance criteria).
  Link the `html_url`.
- The MCP server has no comment-listing tool for issues, so the body is all
  the discussion context available — say so if the user asks about replies.

## List mode — steps

1. **Fetch open issues:** `mcp__github__list_issues` with
   `owner: thiennd2712`, `repo: crash_course_ai_sdd`, `state: "open"`,
   `sort: "updated"`, `direction: "desc"`, `per_page: 100`.
   If exactly 100 come back, page with `page: 2, 3, …` until short.

2. **Fetch in-testing issues:** same call but `state: "all"` and
   `labels: ["in-testing"]` — this catches issues in testing even if they've
   been closed prematurely. Deduplicate against step 1 by issue number.

3. **Filter out pull requests.** GitHub's issues API returns PRs too; drop any
   result that has a `pull_request` key.

4. **Present as a table**, in-testing issues first, then the rest by most
   recently updated:

   | # | Title | Assignee | Labels | State |
   |---|-------|----------|--------|-------|

   - Assignee: the `login` of each entry in `assignees` (comma-separated);
     show *unassigned* if empty.
   - Labels: label names, so `in-testing` is visible at a glance.

5. **Summarize** in one line under the table: total open, how many are
   in-testing, and how many are unassigned.

## Notes

- If no issue carries the `in-testing` label, say so rather than showing an
  empty section — the label may not exist yet on this repo.
- Read-only skill: never create, edit, or close issues here; hand off to
  `01-git-create-issue` or `06-git-update-issue` for that.
