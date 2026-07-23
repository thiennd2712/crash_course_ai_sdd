# <Feature> — Requirements

## Overview

<1–3 sentences: what this feature is and the user value. Note the chosen workflow
variant if relevant.>

---

## Requirement 1: <short title>

**User story:** As a <role>, I want <capability> so that <benefit>.

**Acceptance criteria:**
1. WHEN <trigger> THE SYSTEM SHALL <behavior>.
2. WHILE <state> THE SYSTEM SHALL <behavior>.
3. IF <condition> THEN THE SYSTEM SHALL <behavior>.
4. WHERE <optional feature included> THE SYSTEM SHALL <behavior>.
5. THE SYSTEM SHALL <always-true behavior>.

## Requirement 2: <short title>

**User story:** As a <role>, I want <capability> so that <benefit>.

**Acceptance criteria:**
1. WHEN <trigger> THE SYSTEM SHALL <behavior>.
2. ...

<!-- Keep criteria specific, testable, unambiguous. Number them (1.1, 1.2…) for
traceability from design and tasks. -->

## Edge cases

* <corrupted/empty/oversized input, unavailable dependency, concurrency, empty result…>

<!-- BUGFIX SPEC variant: replace the requirements above with:
## Current behavior
<what happens today, with a concrete repro>
## Expected behavior
<what should happen — as EARS criteria>
## Unchanged behavior (regression guard)
<what must NOT change> -->
