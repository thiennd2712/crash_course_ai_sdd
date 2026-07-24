> ⚙️ Orchestrator: `.claude/orchestrator.md` — read it first for request routing and agent coordination.

# Project Notes for Claude

## GitHub Access (MCP)

GitHub is accessed via the `@modelcontextprotocol/server-github` MCP server, configured in the `"mcp"` section of `opencode.jsonc` (user-level config at `~/.config/opencode/opencode.jsonc`). The server runs on-demand via `npx` — no global install required.

### Required environment variable

Set this **before** starting opencode:

```powershell
$env:GITHUB_TOKEN = "ghp_..."
```

Or add it permanently to your system environment variables.

### Token requirements — must be a **classic** PAT

The token MUST be a **classic** personal access token (`ghp_...`) with the `repo` scope.

**Fine-grained PATs (`github_pat_...`) do not work here.** The bot is only a *collaborator* on `thiennd2712/crash_course_ai_sdd`; fine-grained tokens can only be scoped to repos their resource owner actually owns, so a fine-grained token on the bot account shows "This token does not have access to any repositories" and every API call 404s. This is a documented GitHub limitation, not a misconfiguration. Alternatives, if classic tokens are ever disallowed: move the repo into an organization the bot belongs to, or issue the fine-grained token from the repo owner (`thiennd2712`) instead of the bot.

### TLS on this network

This network intercepts HTTPS with a certificate that is in the Windows system CA store but not in Node's bundled one. Without a fix, every MCP call fails with `MCP error -32603: fetch failed` (Node-level `UNABLE_TO_VERIFY_LEAF_SIGNATURE`).

**Fix:** Set this env var before starting opencode:

```powershell
$env:NODE_OPTIONS = "--use-system-ca"
```

This tells Node.js (v24+) to trust the Windows system certificate store, which already has the network's root CA.

Alternatively, if the corporate CA cert is available as a file, set:

```powershell
$env:NODE_EXTRA_CA_CERTS = "C:\path\to\ca-certificates.crt"
```

### Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `MCP error -32603: fetch failed` on every call | Node TLS trust — set `NODE_OPTIONS=--use-system-ca` before starting opencode (see above) |
| API returns 404 for `thiennd2712/crash_course_ai_sdd` despite valid token | Token is a fine-grained PAT — replace with a classic PAT with `repo` scope (see above) |
| 403 / rate-limit errors | Requests going out unauthenticated — check `GITHUB_TOKEN` was set **before** opencode started |
| No MCP servers listed in `/mcp` | Run `opencode mcp list` in terminal to check status |

## GitHub workflow skills

The scrum-lifecycle skills in `.claude/skills/` use the MCP server (not the `gh` CLI), numbered in SDLC order:

`00-git-list-issues` → `01-git-create-issue` → `02-git-new-branch` → `03-git-create-pr` → `04-git-review-pr` → `05-git-merge-pr` → `06-git-update-issue`

`git-file-history` (unnumbered) summarizes how a file evolved and why; it uses local git (`git log --follow`), not the MCP server.

## Working a plan or task list → use `git-work-tree`

Whenever the user provides a plan or task list — a spec-driven `tasks.md`
(e.g. `.kiro/specs/<feature>/tasks.md`), a pasted checklist, or "do tasks N
and M" against an existing plan — invoke the `git-work-tree` skill to execute
it: two independent tasks at a time, each on its own branch + git worktree,
implemented in parallel, then committed and pushed. The skill's independence
prerequisite governs: if the next tasks are dependent or touch the same files,
work them sequentially on one branch instead (the skill itself says how to
decide). Plan files are only checked off on the base branch after task
branches merge — never from inside the worktrees.
