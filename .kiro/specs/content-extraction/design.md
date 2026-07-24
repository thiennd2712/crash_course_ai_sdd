# Content Extraction — Design

## Architecture

Extend the existing extraction pipeline with four new extractors. The per-page text
extractor is upgraded to also detect titles via font-size analysis. Three new
stateless extractors handle contacts, links, and keywords, fed by concatenated
full-document text.

```text
Client
  │  POST /convert (multipart/form-data)
  ▼
FastAPI Router ──→ Input Validator (unchanged)
  │
  ▼
PDF Service  ──→ pdfplumber.PDF
  │
  ├── Content Extractor ──→ text + title per page ──→ list[ContentEntry]
  ├── Metadata Extractor  (unchanged)
  ├── Table Extractor     (unchanged)
  ├── Contact Extractor ──→ regex on full text ──→ list[str]
  ├── Link Extractor    ──→ regex on full text + annots ──→ list[str]
  ├── Keyword Extractor ──→ freq + stop words ──→ list[KeywordEntry]
  │
  ▼
ConvertResponse (extended Pydantic model)
  │
  ▼
JSON 200 Response
```

## Components

| Module / unit | Responsibility | Status |
|---------------|----------------|--------|
| `app/models.py` | Add `ContentEntry`, `KeywordEntry`; extend `ConvertResponse`; replace `TextEntry` | **Modified** |
| `app/extractors/text.py` | Renamed `extract_text` → `extract_content`; returns `list[ContentEntry]` with text + title | **Modified** |
| `app/extractors/contacts.py` | Regex phone-number extraction from concatenated page text | **New** |
| `app/extractors/links.py` | Regex URL extraction from text + pdfplumber annotation URI extraction from each page | **New** |
| `app/extractors/keywords.py` | Tokenize, lowercase, remove stop words, count top 10 | **New** |
| `app/services/pdf_service.py` | Wire new extractors into `convert_pdf`, rename `text` → `content` | **Modified** |
| `tests/test_content.py` | Integration tests for new fields | **New** |
| `tests/generate_fixtures.py` | Generate test PDFs with contacts, links, large-font titles, repeated keywords | **Modified** |

## Data flow / sequence

1. Client sends `POST /convert` with `multipart/form-data` (field `file`).
2. `validate_upload` checks file presence, MIME, magic bytes, size (unchanged).
3. `pdfplumber.open()` loads the PDF (unchanged).
4. **Content extraction** (`extract_content`): iterates pages, calls
   `page.extract_text()` for `text`, calls `_detect_title(page)` for `title`.
5. **Metadata extraction** (`extract_metadata`): unchanged.
6. **Table extraction** (`extract_tables`): unchanged.
7. **Contact extraction** (`extract_contacts`): concatenates all page text into one
   string, applies phone-number regex, deduplicates.
8. **Link extraction** (`extract_links`): concatenates all page text, applies URL
   regex; also iterates pages for annotation URIs; merges and deduplicates.
9. **Keyword extraction** (`extract_keywords`): concatenates all page text,
   tokenizes on word boundaries, lowercases, removes stop words, counts with
   `Counter.most_common(10)`.
10. Results assembled into extended `ConvertResponse` and returned.

## Data models

```python
class ContentEntry(BaseModel):
    page: int
    text: str
    title: str | None = None

class KeywordEntry(BaseModel):
    word: str
    count: int

class ConvertResponse(BaseModel):
    metadata: MetadataResponse
    content: list[ContentEntry]       # was `text: list[TextEntry]`
    tables: list[TableEntry]
    contacts: list[str]               # NEW
    links: list[str]                  # NEW
    keywords: list[KeywordEntry]      # NEW
```

`TextEntry` is removed (replaced by `ContentEntry`). `MetadataResponse`,
`TableEntry`, and `ErrorResponse` are unchanged.

## Title detection algorithm (`_detect_title`)

```python
def _detect_title(page: pdfplumber.page.Page) -> str | None:
```

**Step 1 — Font-size analysis:**
- Read `page.chars` — each char has `size` (float), `text` (str), `x0`, `top`.
- Group chars by `round(size, 1)` and count occurrences.
- Find the **mode** font size (most common) — the body-text size.
- Collect all chars where `size > body_font_size` — larger-font chars.

**Step 2 — Text reconstruction from larger-font chars:**
- If no larger-font chars exist — skip to fallback.
- Sort larger-font chars by `top` (ascending), then `x0` (ascending).
- Group into lines: chars within `font_size * 0.5` vertical tolerance of each other
  belong to the same line.
- For each line, sort chars by `x0` and concatenate their `text`.
- Return the **first line** of larger-font text, stripped of leading/trailing
  whitespace.

**Step 3 — Fallback:**
- Call `page.extract_text()`, split by `\n`, take the first non-empty line.
- If no text at all — return `None`.

## Contact extraction (phone numbers)

**Regex pattern** (applied to full document text):
```
(?:\+?\d{1,3}[-.\s]?)?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}(?:ext\.?\s*\d+)?
```

Matches: `+1-555-123-4567`, `(555) 123-4567`, `555.123.4567 ext 123`, etc.

**Implementation:** Find all non-overlapping matches with `re.finditer`, strip
surrounding punctuation, deduplicate with `dict.fromkeys()` (preserving order).

## Link extraction

**Text-based URL regex** (applied to full document text):
```
https?://[^\s<>\"{}|\\^`\[\]]+
www\.[^\s<>\"{}|\\^`\[\]]+\.[^\s<>\"{}|\\^`\[\]]+
ftp://[^\s<>\"{}|\\^`\[\]]+
mailto:[^\s<>\"{}|\\^`\[\]]+
```

**Annotation-based extraction:**
- For each page, inspect `page.annots`.
- Each annot dict is checked for a `/A` action containing a `/URI` key.
- URIs are extracted as strings and added to the results.
- The implementation handles both the `uri` key and nested `data` dict paths.

**Merge and deduplicate** both sources into a single list, preserving order
(text-based first, then annotations).

## Keyword extraction

```python
STOP_WORDS: frozenset[str] = frozenset({
    "the", "a", "an", "in", "of", "and", "to", "is", "it", "for",
    "on", "that", "with", "as", "at", "be", "by", "or", "from",
    "this", "are", "was", "but", "not", "we", "they", "has", "had",
    "have", "been", "can", "will", "would", "could", "should", "may",
    "more", "one", "all", "no", "so", "if", "up", "out", "about",
    "than", "then", "also", "into", "over",
})
```

- Tokenize: `re.split(r"\W+", text.lower())`
- Filter: remove empty strings and stop words
- `Counter(tokens).most_common(10)` — `[KeywordEntry(word=w, count=c)]`

## Error handling

- All new extractors operate on already-validated PDF content; they do not raise
  HTTP exceptions.
- Empty/null results from any extractor are safe — the response uses empty
  lists/None values.
- Regex or Counter failures are treated as "no results" (empty lists), not as
  errors.

## Testing strategy

| Level | What | Covers |
|-------|------|--------|
| Unit | Title detection — page with larger-font heading | Req 2.2–2.4 |
| Unit | Title detection — page with uniform font (fallback) | Req 2.3 |
| Unit | Title detection — empty/image-only page | Req 2.4–2.5 |
| Unit | Contact extraction — various phone formats | Req 3.2–3.5 |
| Unit | Contact extraction — no phone numbers | Req 3.5 |
| Unit | Link extraction — text URLs + annotation URIs | Req 4.2–4.5 |
| Unit | Link extraction — no links | Req 4.5 |
| Unit | Keyword extraction — top 10, stop-word exclusion | Req 5.1–5.7 |
| Unit | Keyword extraction — fewer than 10 terms | Req 5.6 |
| Unit | Keyword extraction — empty text | Req 5.7 |
| Integration | `POST /convert` — verify `content[].title`, `contacts`, `links`, `keywords` | Req 6.1–6.2 |
| Regression | Existing tests updated for `text` → `content` rename | Req 1.1–1.3 |
| Regression | Old field `text` no longer present; `content` present | Req 6.1 |

## Impact on existing code

| File | Change |
|------|--------|
| `app/models.py` | Remove `TextEntry`; add `ContentEntry`, `KeywordEntry`; update `ConvertResponse` |
| `app/extractors/text.py` | `extract_text` → `extract_content`; return `ContentEntry` with title |
| `app/services/pdf_service.py` | Import new extractors; rename `text` → `content`; call contacts/links/keywords |
| `tests/test_convert.py` | Update assertions: `text` → `content`, `content` → `text` inside entries |
| `tests/generate_fixtures.py` | Add PDF fixtures with contacts, links, large-font titles, repeated keywords |
| `tests/fixtures/` | New generated PDFs: `contact_doc.pdf`, `link_doc.pdf`, `keyword_doc.pdf`, `title_doc.pdf` |
