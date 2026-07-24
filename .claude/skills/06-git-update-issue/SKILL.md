---
name: 06-git-update-issue
description: Update a GitHub issue — close/reopen, change labels/assignee, post a discussion comment, or move it on a GitHub Project board (Todo/In Progress/Done) — via the GitHub MCP server. Use when the user asks to "update issue status", "close an issue", "reopen", "mark in progress", "move the issue on the board", relabel an issue, or "comment on the issue" / "add a note to the issue" / "reply on the issue".
---

# Update a GitHub issue

This skill covers every kind of issue "update" — a state change,
labels/assignee, a discussion comment, or a Project board move. Clarify which
the user means, then act — using the GitHub MCP server tools (`mcp__github__*`)
on `thiennd2712/crash_course_ai_sdd`. Read-only requests ("read issue #N", "what does the
issue say") belong to `00-git-list-issues` (single-issue mode), not here.

## Preflight

Confirm the `github` MCP server is connected (its `mcp__github__*` tools are
available). If not, `GITHUB_MCP_BOT_TOK` is probably unset — tell the user to
set it and restart Claude Code (check with `/mcp`). All calls take
`owner: thiennd2712`, `repo: crash_course_ai_sdd`.

Fetching the issue with `mcp__github__get_issue` remains the mandatory first
step before most updates below (state notes, label math, comments in context) —
that internal read is part of updating, not a user-facing read mode.

## A) Issue state (open ↔ closed)

The built-in issue lifecycle.

- Inspect first: `mcp__github__get_issue` with `issue_number`.
- Close: `mcp__github__update_issue` with `state: "closed"`.
- Reopen: `mcp__github__update_issue` with `state: "open"`.
- To leave a closing/reopening note, add it with `mcp__github__add_issue_comment`
  before changing state.

## B) Labels / assignee (lightweight status via labels)

Many teams track status with labels like `status: in progress`.

- `mcp__github__update_issue` with `labels` and/or `assignees` **replaces** the
  full set — it does not add/remove incrementally. So first fetch the current
  issue with `mcp__github__get_issue`, compute the new full list, then update.
- The MCP server has no label-listing tool: only use label names the user gave
  or that already appear on issues (`mcp__github__list_issues` shows them).
  A typo'd label gets auto-created on the repo — don't guess.

## C) Discussion comments

Post a comment to an issue's thread — a status note, a question, a finding, or
a reply in an ongoing discussion.

- Use `mcp__github__add_issue_comment` with `issue_number` and `body`
  (markdown supported).
- Read context first: fetch the issue with `mcp__github__get_issue` so the
  comment addresses the actual discussion, not just the title. (The MCP server
  has no comment-listing tool for issues, so the issue body is the context you
  have.)
- If the user gave the comment text verbatim, post it as-is. If they described
  what to say, draft the comment and **show it to the user for confirmation
  before posting** — comments are outward-facing and notify participants.
- Comments are also the right way to leave a note when closing/reopening (A)
  or relabeling (B): post the comment first, then change the state/labels.
- Comments cannot be edited or deleted via this MCP server — get it right
  before posting.

## D) GitHub Project board status (Todo / In Progress / Done)

This is a **Project (v2)** field, and the GitHub MCP server has **no Projects
tools** — it cannot read or move board items. Tell the user this and offer the
fallbacks:

- move the card manually in the GitHub UI, or
- if they explicitly ask, use the `gh` CLI (`gh project item-edit`, needs the
  `project` token scope) as a one-off outside this skill.

Do not fake board status with labels unless the user asks for that.

## Rule

If the user says "update the issue" without specifying, ask whether they mean
close/reopen (A), a status **label** (B), a **comment** (C), or a **Project
board** column (D) before changing anything.
