---
name: 01-git-create-issue
description: Create a GitHub issue with a clear title and structured body (labels, assignee, milestone) via the GitHub MCP server. Use when the user asks to "create an issue", "open an issue", "file a bug", or "log a task" on GitHub.
---

# Create a GitHub issue

Open a well-formed issue on the repo's GitHub remote (`thiennd2712/crash_course_ai_sdd`)
using the GitHub MCP server tools (`mcp__github__*`).

## Preflight

1. Confirm the `github` MCP server is connected — its tools
   (`mcp__github__create_issue`, etc.) should be available. If not, the
   `GITHUB_MCP_BOT_TOK` env var is probably unset; see **MCP server not
   connected** below.
2. Confirm the target repo: owner `thiennd2712`, repo `crash_course_ai_sdd` (verify against
   `git remote -v` if in doubt).

## Steps

1. **Gather the essentials.** You need a concise **title** and a **body**. If the
   user gave a one-liner, draft a body with sections like *Description*,
   *Steps to reproduce* (for bugs), *Expected*, and *Acceptance criteria*, then
   confirm the draft before filing.

2. **Labels.** The MCP server has no label-listing tool, so only apply labels
   the user explicitly names or that you've seen on existing issues
   (`mcp__github__list_issues` shows labels in use). Don't guess label names —
   a nonexistent label gets auto-created on the repo, which pollutes the label
   set.

3. **Create the issue** with `mcp__github__create_issue`:

   - `owner`: `thiennd2712`, `repo`: `crash_course_ai_sdd`
   - `title`, `body` (markdown)
   - optional: `labels` (array), `assignees` (array of logins), `milestone`
     (milestone **number**, not name)

4. **Report** the created issue number and URL from the tool result.

## MCP server not connected

The server is declared in `.mcp.json` and needs `GITHUB_MCP_BOT_TOK` set in the
shell **before** Claude Code starts. Tell the user to set it and restart Claude
Code, then check `/mcp`. Do not fall back to raw API/curl or the `gh` CLI unless
the user asks.
