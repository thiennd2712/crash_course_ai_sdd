# Spec-Driven Development with AWS Kiro

## What Kiro is

**Kiro** is an agentic IDE from AWS built around **spec-driven development (SDD)**:
you define *what* you want to build as a structured, reviewable specification before
the agent writes code. The spec is the source of truth; the code is one
implementation of it.

Kiro goes beyond chat-based autocomplete by combining three pillars:

* **Specs** — structured requirements → design → tasks for a feature or bug.
* **Steering** — persistent, project-wide knowledge that guides every spec.
* **Hooks & MCP** — event-driven automation and external context/tools.

---

## Why SDD

Prompt-to-code is fast but drifts:

* Missing requirements
* Architecture drift
* Hidden assumptions
* Inconsistent implementations
* Poor maintainability

Kiro's flow inserts reviewable artifacts between intent and code:

```text
Prompt
 ↓
Requirements   (requirements.md)
 ↓ approve
Design         (design.md)
 ↓ approve
Tasks          (tasks.md)
 ↓ approve
Implementation
```

Each phase produces a file you review and approve before the next phase begins.
Mistakes are caught early, when they are cheapest to fix.

---

# The Spec Workflow

A Kiro spec is a folder under `.kiro/specs/<feature-name>/` containing the
artifacts for one feature or bug. Every spec follows three core phases.

```text
Requirements  →  Design  →  Tasks
(requirements.md) (design.md) (tasks.md)
```

There are two spec types:

* **Feature Spec** — new or changed behavior. Produces `requirements.md`,
  `design.md`, `tasks.md`.
* **Bugfix Spec** — systematic diagnosis and regression prevention. Produces
  `bugfix.md` (current / expected / unchanged behavior), then design and tasks.

---

# Phase 1 — Requirements

## Goal

Capture **what** must be built, as user stories with testable acceptance criteria.
Not how.

## Output

`requirements.md` (feature) or `bugfix.md` (bug).

## User stories

Each requirement is framed as a user story:

```text
As a recruiter,
I want to upload resumes,
So that I can identify suitable candidates faster.
```

## Acceptance criteria in EARS notation

Kiro writes acceptance criteria in **EARS** — *Easy Approach to Requirements
Syntax*. EARS gives every requirement a fixed, testable grammar built around the
keyword **SHALL**, which makes requirements unambiguous and machine-parseable.

The five EARS patterns:

```text
Ubiquitous (always true):
  THE SYSTEM SHALL <behavior>.

Event-driven:
  WHEN <trigger> THE SYSTEM SHALL <behavior>.

State-driven:
  WHILE <state> THE SYSTEM SHALL <behavior>.

Conditional / unwanted behavior:
  IF <condition> THEN THE SYSTEM SHALL <behavior>.

Optional feature:
  WHERE <feature is included> THE SYSTEM SHALL <behavior>.
```

Examples:

```text
WHEN a user uploads a PDF resume
THE SYSTEM SHALL extract the candidate's skills within 3 seconds.

WHILE an ingestion job is running
THE SYSTEM SHALL reject new uploads with HTTP 429.

IF an uploaded file is corrupted
THEN THE SYSTEM SHALL return HTTP 400 with an error message.
```

Each user story is followed by a numbered list of EARS criteria. The numbering
gives each criterion a stable ID used for traceability and test generation.

## Example `requirements.md` entry

```markdown
### Requirement 1: Resume upload

**User story:** As a recruiter, I want to upload PDF resumes so that the system
can screen candidates.

**Acceptance criteria:**
1. WHEN a user uploads a PDF THE SYSTEM SHALL store it and return a document ID.
2. IF the file is not a PDF THEN THE SYSTEM SHALL reject it with HTTP 400.
3. WHILE storage is unavailable THE SYSTEM SHALL queue the upload and retry.
```

## Requirement quality

Requirements should be specific, testable, unambiguous, necessary, and complete.

```text
Avoid:  The system should be fast.
Prefer: WHEN a query is submitted THE SYSTEM SHALL respond within 2 seconds.
```

---

# Phase 2 — Design

## Goal

Document **how** the system satisfies the requirements.

## Output

`design.md`.

## Typical sections

* **Architecture** — components and how they fit together.
* **Sequence diagrams** — request/response and data flow.
* **Components & responsibilities** — what each part owns.
* **Data models** — schemas and types.
* **APIs / interfaces** — endpoints and contracts.
* **Error handling** — failure modes and responses.
* **Testing strategy** — how requirements will be verified.

Example data flow:

```text
Resume Upload
 ↓
Parser
 ↓
Chunker
 ↓
Embeddings
 ↓
Vector Database
```

Kiro can generate the design from approved requirements (Requirements-First) or
start from the design and derive requirements from it (Design-First — see below).

---

# Phase 3 — Tasks

## Goal

Turn the design into a discrete, trackable implementation plan.

## Output

`tasks.md` — a checklist of small, independently reviewable tasks, each tied back
to the requirements it satisfies.

## Example

```markdown
- [ ] 1. Set up FastAPI project
  - Application starts successfully
  - Health endpoint returns 200
  - _Requirements: 1.1_

- [ ] 2. Implement PDF upload endpoint
  - Accept multipart upload, validate content type
  - _Requirements: 1.1, 1.2_
```

## Wave-based execution

Clicking **Run all Tasks** makes Kiro analyze task dependencies and group them
into **waves**:

```text
Wave 1: all tasks with no dependencies     → run concurrently
        ↓ (wait for the wave to finish)
Wave 2: tasks whose deps are now satisfied  → run concurrently
        ↓
Wave 3: ...
```

* **Waves run sequentially** — each wave waits for the previous one.
* **Tasks within a wave run concurrently.**

This dependency-aware scheduling needs no manual configuration and cuts
wall-clock time significantly for most feature specs.

---

# Workflow Variants

Kiro offers three ways to drive a spec.

## Requirements-First (default)

```text
Requirements  →  Design  →  Tasks
```

Use when you understand the desired behavior but have architectural flexibility.

## Design-First

```text
Design  →  Requirements (derived)  →  Tasks
```

Kiro derives requirements that are feasible given a validated architecture, so the
requirements are guaranteed technically achievable. Use when you already have a
technical design or strict non-functional constraints. After any architecture
change, re-validate requirements to keep feasibility intact.

## Quick Plan

```text
Prompt  →  requirements.md + design.md + tasks.md   (no approval gates)
```

Kiro generates all three artifacts in one pass without stopping for approval. Use
for small, low-risk features where gated review isn't worth the overhead.

---

# Executable Specs

Because EARS requirements have a fixed grammar, Kiro treats specs as
**executable**: it extracts correctness properties from each `SHALL` clause and
**generates property-based tests** that verify the implementation matches the
spec — across many generated inputs, not just hand-picked examples.

```text
EARS requirement
   ↓ extract correctness property
Property-based test (many generated inputs)
   ↓
Pass → requirement demonstrably satisfied
Fail → counterexample input that violates the spec
```

For **bugfix specs**, the explicitly documented **unchanged behavior** becomes
regression tests, so a fix cannot silently break adjacent behavior.

This is what keeps the spec — not the code — the source of truth: tests derive
from requirements, so drift between them is detected automatically.

---

# Steering

**Steering** is persistent, project-wide knowledge that guides Kiro on *every*
spec and chat, stored in `.kiro/steering/`. Use it to encode what should never be
re-explained per feature.

Kiro generates a default set:

```text
.kiro/steering/
├── product.md     # what the product is and who it's for
├── tech.md        # stack, libraries, conventions, constraints
└── structure.md   # directory layout, module boundaries
```

You can add custom steering files (coding standards, team workflows, review
rules). Steering is to the whole repository what a spec is to a single feature.

---

# Agent Hooks

**Hooks** are event-driven automations that trigger the agent to run a task in the
background. Triggers include file **save / create / delete** and **manual**
invocation.

```text
On save of a source file   → run/update the matching tests
On save of an API handler  → regenerate the API docs
Manual "review" hook       → run a checklist against the diff
```

Hooks keep derived artifacts (tests, docs) in sync without manual steps.

---

# MCP Servers

Kiro connects to external tools and context sources through the **Model Context
Protocol (MCP)** — databases, issue trackers, internal APIs, documentation. This
lets the agent pull real project context into requirements and design instead of
guessing.

---

# Working with Specs in Chat

Reference a spec with the **`#spec`** context provider in chat so the agent stays
aligned with the documented requirements, design, and tasks instead of drifting.

---

# Project Structure

Kiro stores steering and specs under a `.kiro/` directory, with one folder per
spec so features iterate independently:

```text
.kiro/
├── steering/
│   ├── product.md
│   ├── tech.md
│   └── structure.md
└── specs/
    ├── resume-screening/        # one folder per feature spec
    │   ├── requirements.md      # or bugfix.md for a bugfix spec
    │   ├── design.md
    │   └── tasks.md
    └── candidate-search/
        ├── requirements.md
        ├── design.md
        └── tasks.md

src/
tests/
docs/
```

---

# Best Practices

* **Choose the right variant.** Requirements-First when behavior is known but the
  architecture is open; Design-First when the architecture is fixed or
  constrained.
* **One spec per feature.** Prefer multiple small specs over one monolithic spec
  so teams can iterate in parallel.
* **Version-control specs with code.** Store `.kiro/` in the repo; share across
  teams via Git submodules or package references.
* **Iterate continuously.** Update requirements, refine design, and sync so the
  task list stays current. In Design-First, re-validate requirements after
  architecture changes.
* **Write detailed bug descriptions** and document **unchanged behavior** so
  property-based tests prevent regressions.
* **Use `#spec` in chat** to keep implementation aligned with the spec.

---

# Core Principles

* **Requirements before code** — every implementation decision traces to a
  requirement.
* **Human approval gates** — review each phase before the next (except Quick Plan).
* **Explicit thinking** — architecture, trade-offs, and assumptions are documented.
* **Traceability** — requirement → design → task → test, end to end.
* **Incremental execution** — small, reviewable, dependency-mapped tasks.

---

# The Final Idea

> Code is not the product.
> The specification is the product.
> Code is simply one implementation of that specification.

A feature is complete when its requirements are **demonstrably satisfied** — not
merely when the code compiles.
