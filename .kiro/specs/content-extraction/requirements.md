# Content Extraction — Requirements

## Overview

Extend the existing `POST /convert` endpoint with structured content extraction. The
top-level `text` array is renamed to `content` and each page entry gains a `title`
field. Three new top-level fields are added: `contacts` (phone numbers), `links`
(URLs + hyperlinks), and `keywords` (document-wide top 10 frequent terms).
Workflow variant: **Requirements-First**.

---

## Requirement 1: Per-page schema refinement

**User story:** As a developer, I want a general, extensible per-page content schema
so that each page can carry multiple enrichment fields over time.

**Acceptance criteria:**
1. THE SYSTEM SHALL rename the top-level `text` array to `content`.
2. Each entry in `content` SHALL have `page` (1-indexed integer), `text` (string — the
   extracted page text), and `title` (string or null).
3. THE SYSTEM SHALL preserve the existing behavior: `text` SHALL contain the extracted
   page text (empty string for image-only pages), unchanged from the current `content`
   field.

---

## Requirement 2: Title detection per page

**User story:** As a developer, I want each page entry to include a detected title so
that I can understand document structure at the page level.

**Acceptance criteria:**
1. WHEN a valid PDF is uploaded THE SYSTEM SHALL detect a title for each page and
   populate the `title` field in the corresponding `content` entry.
2. THE SYSTEM SHALL identify a title by detecting text with a notably larger font size
   than the page's body text (majority font size).
3. WHERE no larger-font text exists on a page THE SYSTEM SHALL fall back to the first
   line of meaningful text on that page.
4. IF a page contains no extractable text THEN THE SYSTEM SHALL set `title` to `null`
   for that page.
5. IF no meaningful title can be identified (empty first line, whitespace-only) THEN
   THE SYSTEM SHALL set `title` to `null`.

---

## Requirement 3: Phone number extraction

**User story:** As a developer, I want to extract phone numbers from PDF content so
that I can collect contact information from documents.

**Acceptance criteria:**
1. WHEN a valid PDF is uploaded THE SYSTEM SHALL extract all phone numbers from the
   document text and return them in a top-level `contacts` array of strings.
2. THE SYSTEM SHALL detect phone numbers in any common format including international
   (`+1-555-123-4567`), dashes (`555-123-4567`), dots (`555.123.4567`), spaces
   (`555 123 4567`), parentheses (`(555) 123-4567`), and with extensions.
3. THE SYSTEM SHALL return each phone number as raw text as found in the document (no
   normalization).
4. THE SYSTEM SHALL return deduplicated results — duplicate occurrences SHALL appear
   only once.
5. IF no phone numbers are found THEN THE SYSTEM SHALL return an empty list.
6. THE SYSTEM SHALL detect international phone numbers with space-separated
   variable-size digit groups, including country codes followed by 2–6 digit groups
   of 1–4 digits each (e.g. `+99 88 7777 6666`, `+99 55 444 333 222 111`).
7. THE SYSTEM SHALL only extract sequences containing 7 or more total digits
   (excluding non-digit separator characters such as dashes, dots, spaces, and
   parentheses) as contacts.
8. THE SYSTEM SHALL NOT treat newline (`\n`), tab (`\t`), or carriage-return
   (`\r`) characters as valid phone number separators.

---

## Requirement 4: Link extraction

**User story:** As a developer, I want to extract links from PDFs so that I can
collect all web addresses and resource references.

**Acceptance criteria:**
1. WHEN a valid PDF is uploaded THE SYSTEM SHALL extract all links from the document
   and return them in a top-level `links` array of strings.
2. THE SYSTEM SHALL detect URLs in text content matching patterns: `http://`,
   `https://`, `www.`, `ftp://`, and `mailto:`.
3. THE SYSTEM SHALL also extract hyperlink annotations embedded in PDF pages (via
   pdfplumber's annotation API).
4. THE SYSTEM SHALL return deduplicated results.
5. IF no links are found THEN THE SYSTEM SHALL return an empty list.

---

## Requirement 5: Keyword frequency extraction

**User story:** As a developer, I want a ranked list of the most frequent terms in a
document so that I can understand its main topics at a glance.

**Acceptance criteria:**
1. WHEN a valid PDF is uploaded THE SYSTEM SHALL extract the top 10 most frequent
   words document-wide and return them in a top-level `keywords` array.
2. THE SYSTEM SHALL exclude a hardcoded set of common English stop words (the, a, an,
   in, of, and, to, is, it, for, on, that, with, as, at, be, by, or, from, this, are,
   was, but, not, we, they, has, had, have, been, can, will, would, could, should, may,
   more, one, all, no, so, if, up, out, about, than, then, also, into, over).
3. THE SYSTEM SHALL normalize words to lowercase before counting.
4. THE SYSTEM SHALL split text on word boundaries (whitespace and punctuation) to
   identify individual words.
5. Each keyword entry SHALL have `word` (string) and `count` (integer) fields, sorted
   by count descending.
6. IF the document contains fewer than 10 unique non-stop-word terms THEN THE SYSTEM
   SHALL return all available terms.
7. IF no text is extractable THEN THE SYSTEM SHALL return an empty list.

---

## Requirement 6: Response schema

**User story:** As a developer, I want a consistent, well-documented JSON schema so
that I can parse the response reliably.

**Acceptance criteria:**
1. THE SYSTEM SHALL return every successful response with the following top-level
   structure:
   ```json
   {
     "metadata": { ... },
     "content": [
       { "page": 1, "text": "...", "title": "Annual Report" },
       { "page": 2, "text": "...", "title": null }
     ],
     "tables": [ ... ],
     "contacts": ["+99 88 7777 6666"],
     "links": ["https://example.com"],
     "keywords": [{ "word": "report", "count": 12 }],
     "emails": ["contact@example.com"]
   }
   ```
2. THE SYSTEM SHALL set the `Content-Type` response header to `application/json`.

---

## Requirement 7: Email extraction

**User story:** As a developer, I want to extract email addresses from PDF content so
that I can collect contact information from documents.

**Acceptance criteria:**
1. WHEN a valid PDF is uploaded THE SYSTEM SHALL extract all email addresses from the
   document text and return them in a top-level `emails` array of strings.
2. THE SYSTEM SHALL match email addresses using standard pattern (`local@domain.tld`),
   without requiring a `mailto:` prefix.
3. THE SYSTEM SHALL return deduplicated results — duplicate occurrences SHALL appear
   only once.
4. IF no emails are found THEN THE SYSTEM SHALL return an empty list.

---

## Edge cases

| Edge case | Expected behavior |
|-----------|-------------------|
| PDF with no phone numbers, links, or keywords | Each field returns an empty `[]` |
| Phone numbers inside long numeric strings (e.g., serial numbers) | May produce false positives — acceptable trade-off; regex-based only |
| URL-like strings in non-link prose context | Still included — extraction, not semantic classification |
| PDF hyperlinks as annotations only (not in visible text) | Captured via annotation extraction (Req 4.3) |
| All text on a page at uniform font size | Title falls back to first line of text (Req 2.3) |
| Multi-word phrases as keywords | Out of scope — single-word frequency only |
| CJK or non-Latin phone number formats | Out of scope — regex targeting Latin-digit formats only |
| Image-only PDF (zero extractable text) | All extraction fields return empty `[]`; existing behavior unchanged |
| Empty page first line / whitespace-only | `title` set to `null` (Req 2.5) |
| International numbers with 4+ space-separated digit groups | Detected as contacts (Req 3.6) |
| Number with fewer than 7 total digits | Not extracted as a contact (Req 3.7) |
| Digit groups separated by newlines | Not extracted as a single phone number (Req 3.8) |
| Standalone email without `mailto:` prefix | Extracted into `emails` (Req 7.2) |
| Email embedded in prose (e.g., "Contact us at user@domain.tld for info") | Extracted into `emails` |
