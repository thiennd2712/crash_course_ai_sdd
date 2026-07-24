---
name: kiro-spec
description: Author or update a feature/bug spec using AWS Kiro's spec-driven development (requirements → design → tasks, EARS notation, approval gates). Use when the user wants to create a spec, plan a feature the Kiro way, write requirements/design/tasks, add a .kiro spec, or do spec-driven development. Also use when the user asks to work on / address an open GitHub issue that amounts to a new feature, enhancement, or framework/library migration. Writes to .kiro/specs/<feature>/.
triggers:
  - when the user asks to discuss with them about new feature/story
  - when the user asks to work on, address, or implement an open GitHub issue that is a new feature or a framework/library migration
---

# Kiro Spec-Driven Development

Drive a feature or bugfix through Kiro's three artifacts so the **spec is the source of
truth** and code is one implementation of it. Full methodology:
`KIRO_SPEC_DRIVEN_DEVELOPMENT.md` (repo root) and `reference.md` (next to this file).

## When to use

Creating or updating a spec, planning a feature, writing requirements/design/tasks, or
any "do this the Kiro way" / spec-driven request. Working an open GitHub issue that
describes a new feature or a framework/library migration (as opposed to a trivial fix)
is also a spec-driven request — the issue is the seed for the spec. For an existing
spec, edit the relevant artifact in place and keep the three files in sync.

## Before you start

0. **If the work is driven by a GitHub issue:** fetch it first with the
   `00-git-list-issues` skill (single-issue mode) — never work from memory of the issue.
   Derive the kebab-case `<feature>` name from the issue title
   (e.g. #8 "Migrate to Langchain" → `langchain-migration`). Seed Phase 1 from the
   issue's description/motivation/acceptance criteria (refine into EARS, don't copy
   verbatim) and record traceability in `requirements.md` (e.g. "Source: issue #8").
   Trivial fixes don't need this skill. Around the spec, hand off to the companion
   skills: `02-git-new-branch` to start the branch, `03-git-create-pr` once a
   task's work is ready for review, `06-git-update-issue` to comment / move the
   issue (e.g. to In Progress).
1. **Read steering** if present: `.kiro/steering/{product,tech,structure}.md`. Honor that
   project-wide knowledge (stack, conventions, layout) instead of re-asking it.
2. **Pick the spec type:** Feature Spec (`requirements.md`) or Bugfix Spec (`bugfix.md`
   with current / expected / unchanged behavior).
3. **Pick the workflow variant** and tell the user which you're using:
   - **Requirements-First** (default) — behavior known, architecture open.
   - **Design-First** — architecture fixed/constrained; derive feasible requirements from it.
   - **Quick Plan** — generate all three artifacts in one pass, no gates (small/low-risk only).
4. Choose a kebab-case `<feature>` name. Artifacts go in `.kiro/specs/<feature>/`.

## The workflow (approval gates between phases)

Run phases in order. **Stop after each phase and get the user's approval before the next**
(skip gates only for Quick Plan). Catch problems early, when they're cheap.

```text
Requirements  → approve → Design  → approve → Tasks  → approve → Implementation
```

### Phase 1 — Requirements (`requirements.md`)
Capture WHAT, not how. Each requirement = a user story + numbered **EARS** acceptance
criteria. EARS patterns (keyword **SHALL**):

- Ubiquitous: `THE SYSTEM SHALL <behavior>.`
- Event: `WHEN <trigger> THE SYSTEM SHALL <behavior>.`
- State: `WHILE <state> THE SYSTEM SHALL <behavior>.`
- Conditional: `IF <condition> THEN THE SYSTEM SHALL <behavior>.`
- Optional: `WHERE <feature included> THE SYSTEM SHALL <behavior>.`

Criteria must be specific, testable, unambiguous. Number them (`1.1`, `1.2`) for
traceability. Cover edge cases. See `templates/requirements.md`.

### Phase 2 — Design (`design.md`)
Define HOW the requirements are met: architecture, components & responsibilities,
data flow / sequence, data models, APIs/interfaces, error handling, testing strategy.
Every design element should trace to a requirement. See `templates/design.md`.

### Phase 3 — Tasks (`tasks.md`)
Decompose the design into small, dependency-ordered, independently reviewable tasks.
Each task is a checkbox and references the requirement IDs it satisfies
(`_Requirements: 1.2, 3.1_`). Mark already-implemented work `[x]`, remaining `[ ]`.
Order so independent tasks can run in parallel ("waves"). See `templates/tasks.md`.

### Phase 4 — Implementation
Build only what the spec defines. Don't invent architecture or add unspecified features.
If reality forces a change, update the spec first, then the code.

## Rules

- The spec is the product — keep the three artifacts consistent; update the spec before
  changing behavior.
- One spec per feature; prefer several small specs over one monolith.
- Never write secrets/keys into any artifact (refer to env vars).
- A feature is "done" when its requirements are demonstrably satisfied — not when code
  merely compiles.
