---
name: coding-best-practices
description: Enforce key coding principles when writing or reviewing code — no magic strings, single-responsibility functions, prefer immutability, avoid duplication (DRY).
triggers:
  - when generating new functions or types
  - when refactoring existing code
  - when the user asks to write or modify code
---

Apply all of the following principles to any code you write or modify:

## 1. No magic strings — use named constants

Never scatter raw string/number literals across logic. Define them once as a named constant, enum, or const object and reference that name everywhere.

**Bad:** `if (status === "failed") ...`
**Good:** `if (status === FileStatus.Failed) ...`

For TypeScript: prefer `const` objects with `as const` + a derived type alias so the values are usable at both compile-time and runtime.

## 2. Single-responsibility functions

Each function should do exactly one thing. If a function both mutates state AND classifies/maps a value, split it.

- A function that builds a new value from an input → pure transformer, returns a new value
- A function that accumulates/merges → accepts a target and a source, mutates only the target
- Never mix "create" and "merge" concerns in one function

## 3. Prefer immutability — return new values, don't mutate inputs

When a function computes a result from an input, return a new object/array rather than mutating the input in place. Mutation should be explicit and localized (e.g., an `accumulate(base, add)` helper that is clearly about accumulation).

**Bad:** a function that receives a report and silently increments its fields as a side effect
**Good:** a function that receives an outcome and returns a fresh report; a separate function that merges two reports

## 4. DRY — single source of truth

Every piece of domain knowledge (a set of valid values, a mapping, a threshold) should be defined in exactly one place.

- String-valued enums and status sets belong in the model/types file, not scattered inline
- If the same logic appears in two places, extract it
- If the same constant appears in two places, name it and import it

## Applying these principles

When you see existing code that violates these rules and the task touches that code, fix it as part of the change — but only what the task touches. Don't refactor unrelated code.

When generating new code from scratch, apply all four principles by default without waiting to be asked.
