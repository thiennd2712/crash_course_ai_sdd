---
description: Complete setup guide — bootstrap any new project with the full orchestration system (AI orchestrator + 11 skills + GitHub MCP) in under 5 minutes.
---

# AI Orchestration System — Setup Guide

## Overview

This `.claude/` folder contains a complete **AI orchestration system** that transforms opencode into a production-grade software factory. Everything is self-contained — copy this folder to any new project and it works immediately.

### What it gives you

| Layer | What |
|---|---|
| **Orchestrator** | `orchestrator.md` — master coordinator that routes every request to the right skill or sub-agent |
| **11 Skills** | 7 GitHub SDLC + `kiro-spec` (spec-driven dev) + `git-work-tree` (parallel exec) + `git-file-history` + `coding-best-practices` |
| **GitHub MCP** | Server config in `opencode.jsonc` — issue, branch, PR, merge all through chat |
| **Project steering** | `.kiro/steering/{product,tech,structure}.md` — conventions that travel with the codebase |

---

## 1. File Inventory

```
.claude/
├── SETUP.md                          ← THIS FILE — setup instructions
├── CLAUDE.md                         ← Project notes (loaded by Claude/opencode)
├── orchestrator.md                   ← Master orchestrator prompt (YAML frontmatter)
└── skills/
    ├── 00-git-list-issues/SKILL.md   ← View / fetch GitHub issues
    ├── 01-git-create-issue/SKILL.md  ← File a new bug or task
    ├── 02-git-new-branch/SKILL.md    ← Create a git branch
    ├── 03-git-create-pr/SKILL.md     ← Open a pull request
    ├── 04-git-review-pr/SKILL.md     ← Read-only PR review
    ├── 05-git-merge-pr/SKILL.md      ← Merge after approval + CI
    ├── 06-git-update-issue/SKILL.md  ← Close, comment, move on board
    ├── git-file-history/SKILL.md     ← Trace file evolution via git log
    ├── git-work-tree/SKILL.md        ← Parallel task execution (2 worktrees)
    ├── kiro-spec/SKILL.md            ← Spec-driven development (BMAD)
    └── coding-best-practices.md      ← Code quality enforcement
```

### Optional companion directories

```
.kiro/
├── steering/
│   ├── product.md                    ← Product description & scope
│   ├── tech.md                       ← Stack, libraries, conventions
│   └── structure.md                  ← Directory layout & module boundaries
└── specs/                            ← Feature specs (one folder per feature)
    └── <feature>/
        ├── requirements.md
        ├── design.md
        └── tasks.md
```

---

## 2. Prerequisites

| Tool | Version | Why |
|---|---|---|
| **opencode** | ≥ 1.18 | The AI coding assistant — all orchestration runs through it |
| **Node.js** | ≥ 18 | Required for MCP server (`npx`) |
| **npx** | (bundled with npm) | Runs `@modelcontextprotocol/server-github` on-demand |
| **git** | ≥ 2.30 | Branch, commit, worktree operations |
| **GitHub classic PAT** | `ghp_...` | Token with `repo` scope for GitHub API access |

---

## 3. Quick Start — New Project Setup

### Step 1 — Copy `.claude/` into your project

```bash
# From an existing project that has the system:
cp -r /path/to/source/.claude /path/to/new-project/.claude

# Or just copy the skills subdir if you already have a .claude folder:
cp -r /path/to/source/.claude/skills /path/to/new-project/.claude/skills
```

> The `.claude/` folder is designed to be **self-contained and portable**. All paths in skills and config are relative.

### Step 2 — Set environment variables

> **Token verification:** skip to section 9 for a quick sanity check after set.



```powershell
# REQUIRED: GitHub API token (classic PAT with repo scope)
$env:GITHUB_TOKEN = "ghp_..."

# RECOMMENDED: TLS fix for corporate networks with SSL inspection
$env:NODE_OPTIONS = "--use-system-ca"

# Verify they're set
echo "GITHUB_TOKEN=$env:GITHUB_TOKEN"
echo "NODE_OPTIONS=$env:NODE_OPTIONS"
```

Or add them permanently via Windows **Environment Variables** (User variables):

| Variable | Value | Purpose |
|---|---|---|
| `GITHUB_TOKEN` | `ghp_...` | Classic PAT, `repo` scope |
| `NODE_OPTIONS` | `--use-system-ca` | Node.js TLS — trust Windows CA store |

### Step 3 — Configure opencode MCP server

The GitHub MCP server config lives in `~/.config/opencode/opencode.jsonc`. If it doesn't exist, create it:

```json
{
  "$schema": "https://opencode.ai/config.json",

  "mcp": {
    "github": {
      "type": "local",
      "command": [
        "npx",
        "-y",
        "@modelcontextprotocol/server-github"
      ]
    }
  }
}
```

Alternatively, add it via CLI:

```powershell
opencode mcp add github -- npx -y @modelcontextprotocol/server-github
```

### Step 4 — Create steering files (`.kiro/steering/`)

Copy the `.kiro/steering/` folder or create these 3 files with your project's context:

| File | Content |
|---|---|
| **`product.md`** | What the product is, who it's for, core capabilities, out-of-scope |
| **`tech.md`** | Runtime, frameworks, libraries (with versions), code style, env vars, testing convention |
| **`structure.md`** | Directory layout, module responsibilities, naming conventions, how to add new features |

These steering files are consumed by the `kiro-spec` skill every time you start a new feature.

### Step 5 — Start opencode and verify

```powershell
# Start opencode in your project root
opencode
```

Once in opencode, verify everything works:

```
# In opencode chat, try:
"show me my MCP servers"
# → should list "github" as connected

"list open issues"
# → should fetch from GitHub (if token is valid)
```

---

## 4. Environment Details

### GitHub Token

| Requirement | Detail |
|---|---|
| **Type** | Classic PAT (`ghp_...`) — **fine-grained PATs (`github_pat_...`) do NOT work** |
| **Scope** | `repo` (full control) |
| **Where created** | GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) |
| **Why classic** | Fine-grained PATs can only access repos owned by the token's resource owner. A bot that's only a *collaborator* on a repo will get 404 on every API call. |

### TLS / SSL

If you're on a corporate network with SSL inspection (HTTPS interception):

| Problem | Solution |
|---|---|
| `MCP error -32603: fetch failed` with `UNABLE_TO_VERIFY_LEAF_SIGNATURE` | Set `$env:NODE_OPTIONS = "--use-system-ca"` before starting opencode |
| Network CA is in Windows certificate store | `--use-system-ca` tells Node.js (v24+) to trust the system store |
| Fallback | Download the CA cert and set `$env:NODE_EXTRA_CA_CERTS = "C:\path\to\ca.crt"` |

---

## 5. Verification Checklist

Run this after setup to confirm every component is operational:

| # | Check | How | Expected |
|---|---|---|---|
| 1 | **opencode version** | `opencode --version` | ≥ 1.18.x |
| 2 | **Node.js** | `node --version` | ≥ 18 |
| 3 | **GitHub MCP** | `opencode mcp list` | `✓ github connected` |
| 4 | **Token valid** | In opencode: *"list open issues"* | Returns issues (or empty list) |
| 5 | **Skills loaded** | In opencode: skills should auto-detect from `.claude/skills/` | Skills available in chat |
| 6 | **Orchestrator referenced** | Check `.claude/CLAUDE.md` line 1 | Reference to `orchestrator.md` exists |

---

## 6. Token Verification

Run these checks to confirm `GITHUB_TOKEN` and MCP are operational:

```powershell
# 1. Confirm env var is loaded
if ($env:GITHUB_TOKEN) {
  "✓ GITHUB_TOKEN = $($env:GITHUB_TOKEN.Substring(0,4))... (length: $($env:GITHUB_TOKEN.Length))"
} else {
  "✗ GITHUB_TOKEN not set"
  "  → Run: `$env:GITHUB_TOKEN = 'ghp_...'"
}

# 2. MCP server status
opencode mcp list

# 3. Quick GitHub API sanity check (replace with your repo)
curl.exe -s -H "Authorization: Bearer $env:GITHUB_TOKEN" `
  "https://api.github.com/repos/thiennd2712/crash_course_ai_sdd" `
  | Select-String -Pattern '"full_name"'
```

Expected output:
```
✓ GITHUB_TOKEN = ghp_... (length: 40)
┌─ MCP Servers
│  ✓ github connected
└─
  "full_name": "thiennd2712/crash_course_ai_sdd"
```

---

## 7. Agent Configuration

The orchestrator assigns a specific AI model to each agent type:

| Agent | Mode | Model | Purpose |
|---|---|---|---|
| `plan` | primary | `deepseek/deepseek-reasoner` | Requirements, issue analysis, spec writing |
| `designer` | subagent | `deepseek/deepseek-v4-pro` | Architecture, planning, task decomposition |
| `build` | primary | `deepseek/deepseek-v4-flash` | Implementation (free tier prioritized) |
| `tester` | subagent | `deepseek/deepseek-v4-flash` | Test writing, test execution, verification |
| `explore` | subagent | `deepseek/deepseek-reasoner` | Code research, investigation |

### To change a model

1. Edit the real config at `~/.config/opencode/opencode.jsonc`
2. Change `agent.<name>.model` field:
   ```jsonc
   "build": {
     "model": "deepseek/deepseek-v4-pro",  // ← change here
     ...
   }
   ```
3. Or tell the orchestrator inline: *"switch build model to v4-pro"*

### Available models

```
deepseek/deepseek-reasoner    (reasoning, analysis)
deepseek/deepseek-v4-pro      (design, planning)
deepseek/deepseek-v4-flash    (coding, testing — free tier)
```

### Fallback strategy

Same provider, one API key. When free credits are exhausted on `v4-flash`:
- Rate limits kick in automatically
- Switch to a topped-up API key, or
- Instruct: *"switch to paid model"* or *"use v4-pro instead"*

---

## 8. Workflow Examples

Once verified, try these example commands in opencode to exercise the full pipeline:

### Spec-Driven Feature Pipeline

```
"let's build a user authentication module"
→ Orchestrator routes to kiro-spec
→ Creates .kiro/specs/user-auth/requirements.md, design.md, tasks.md
→ After approval: creates branch, implements, PR, merge

"thanks, the spec looks good"
→ 02-git-new-branch (creates feature branch)
→ Implementation (via skills or sub-agents)
→ 03-git-create-pr (opens PR)
→ 04-git-review-pr → 05-git-merge-pr (review + merge)
→ 06-git-update-issue (move to Done)
```

### Bug Fix

```
"file a bug: PDF extraction fails on encrypted files"
→ 01-git-create-issue (creates GitHub issue)

"work on issue #12"
→ Orchestrator checks spec gate
→ 02-git-new-branch
→ Fix implementation
→ 03-git-create-pr
```

### Parallel Tasks

```
"run tasks 3 and 4 from the spec"
→ git-work-tree (spins up 2 worktrees in parallel)
→ Each sub-agent implements one task
→ Both commit and push
→ Clean up worktrees
```

---

## 9. File-by-File Responsibility

| File | You must edit for new project? | What to change |
|---|---|---|
| `CLAUDE.md` | ✅ **Yes** | Update GitHub org/repo name, troubleshooting if different network |
| `orchestrator.md` | ❌ No | Self-contained — references skills by relative path |
| `skills/*` | ❌ No | Portable — all paths relative to `.claude/skills/` |
| `.kiro/steering/*` | ✅ **Yes** | Rewrite for your product, tech stack, and project structure |
| `opencode.jsonc` | ❌ No | User-level config, not project-specific |

---

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| `MCP error -32603: fetch failed` | Set `NODE_OPTIONS=--use-system-ca` — network TLS interception |
| `404` on GitHub API calls | Token is fine-grained PAT → replace with classic PAT (`ghp_...`) |
| `403` / rate-limit | `GITHUB_TOKEN` not set before opencode started → restart opencode |
| Skills not detected | Ensure `.claude/skills/<name>/SKILL.md` exists with valid YAML frontmatter |
| Orchestrator not routing | Check `CLAUDE.md` line 1 references `orchestrator.md` |
