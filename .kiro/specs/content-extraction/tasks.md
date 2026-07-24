# Content Extraction — Tasks

> Status: **partially implemented** — tasks 1–17 are complete; tasks 18–20 remain.

- [x] 1. Update Pydantic models
  - Remove `TextEntry`, add `ContentEntry` (`page`, `text`, `title: str | None`)
  - Add `KeywordEntry` (`word`, `count`)
  - Update `ConvertResponse`: rename `text` → `content` (type `list[ContentEntry]`), add `contacts`, `links`, `keywords`
  - _Requirements: 1.1, 1.2, 6.1_

- [x] 2. Rename and extend text extractor to content extractor
  - Rename `extract_text` → `extract_content`, return `list[ContentEntry]`
  - Implement `_detect_title(page)` — font-size analysis with first-line fallback
  - Update imports: `TextEntry` → `ContentEntry`
  - _Requirements: 1.3, 2.1–2.5_

- [x] 3. Implement contact (phone number) extractor
  - Create `app/extractors/contacts.py` with `extract_contacts(all_text: str) → list[str]`
  - Compile phone-number regex
  - Deduplicate in order of first appearance
  - _Requirements: 3.1–3.5_

- [x] 4. Implement link extractor
  - Create `app/extractors/links.py` with `extract_links(pdf: pdfplumber.PDF) → list[str]`
  - Text-based regex for `http://`, `https://`, `www.`, `ftp://`, `mailto:`
  - Annotation-based: iterate `page.annots` for `/URI` entries
  - Merge both sources, deduplicate in order
  - _Requirements: 4.1–4.5_

- [x] 5. Implement keyword extractor
  - Create `app/extractors/keywords.py` with `extract_keywords(all_text: str) → list[KeywordEntry]`
  - Hardcoded `STOP_WORDS` constant
  - Tokenize with `re.split(r"\W+", text.lower())`, filter stop words, `Counter.most_common(10)`
  - _Requirements: 5.1–5.7_

- [x] 6. Wire new extractors into PDF service
  - Update `pdf_service.py`: import new extractors, rename `text` → `content`
  - Concatenate page texts into one string, pass to contacts/keywords extractors
  - Pass `pdf` object to links extractor (for annotations)
  - _Requirements: 6.1, 6.2_

- [x] 7. Add test PDF fixtures for new fields
  - `contact_doc.pdf` — contains various phone number formats
  - `link_doc.pdf` — contains http/https/www/mailto/ftp URLs and hyperlink annotations
  - `keyword_doc.pdf` — contains repeated keywords for frequency testing
  - `title_doc.pdf` — contains large-font headings and uniform-font pages
  - Update `tests/generate_fixtures.py`
  - _Requirements: all_

- [x] 8. Update existing tests for schema rename
  - In `tests/test_convert.py`: `response.json()["text"]` → `["content"]`, inner `["content"]` → `["text"]`
  - Verify all existing assertions still pass
  - _Requirements: 1.1, 6.1_

- [x] 9. Write new tests for content extraction
  - `tests/test_content.py`: integration test verifying `contacts`, `links`, `keywords`, `content[].title`
  - Unit tests for each new extractor function
  - _Requirements: 2.1–5.7_

- [x] 10. Run full test suite and verify
  - `python -m pytest tests/ -v`
  - All existing and new tests pass
  - No `text` field leakage in response
  - _Requirements: all_

- [x] 11. Fix phone regex to support international formats with variable-size space-separated groups
  - Update `_PHONE_REGEX` in `app/extractors/contacts.py` to allow 2–6 digit groups of 1–4 digits each
  - Verify with the example input: `+99 88 7777 6666`, `+99 55 444 333 222 111`
  - _Requirements: 3.2, 3.6_

- [x] 12. Implement email extractor
  - Create `app/extractors/emails.py` with `extract_emails(all_text: str) → list[str]`
  - Regex pattern for `local@domain.tld` (no `mailto:` required)
  - Deduplicate in order of first appearance
  - _Requirements: 7.1–7.4_

- [x] 13. Wire email extractor into PDF service and models
  - Add `emails: list[str] = []` to `ConvertResponse` in `app/models.py`
  - Call `extract_emails()` in `pdf_service.py`
  - _Requirements: 6.1, 7.1_

- [x] 14. Add test fixture for international phones and emails
  - `international_contact.pdf` — contains multi-group international phone numbers and standalone email addresses
  - Update `tests/generate_fixtures.py`
  - _Requirements: 3.6, 7.1_

- [x] 15. Add unit tests for phone regex and email extraction
  - `test_extract_international_contacts` — covers `+99 88 7777 6666`, `+99 55 444 333 222 111`, `+99 7 44 77 49 24`
  - `test_extract_emails` — covers `user@domain.tld`, `user@domain.co.uk`
  - `test_extract_emails_empty` — empty text → empty list
  - _Requirements: 3.6, 7.1–7.4_

- [x] 16. Add integration test matching the exact example input
  - Input text: `"Vietnam: +99 88 7777 6666 North America: +1 844 555 0199\n+99 88 7777 6655 Europe: +99 7 44 77 49 24\nAustralia: +99 411 555 342 Japan: +99 55 444 333 222 111\nEmail: contact@example.com Website: www.example.com"`
  - Expected contacts: `["+1 844 555 0199", "+99 88 7777 6655", "+99 7 44 77 49 24", "+99 411 555 342", "+99 55 444 333 222 111", "+99 88 7777 6666"]`
  - Expected emails: `["contact@example.com"]`
  - _Requirements: 3.6, 7.1_

- [x] 17. Run full test suite
  - `python -m pytest tests/ -v`
  - All existing and new tests pass
  - _Requirements: all_

- [ ] 18. Tighten phone regex to prevent false positives on short numbers and newline-separated digits
  - Enforce minimum 7 total digits (excluding non-digit separators) in `extract_contacts`
  - Exclude `\n`, `\t`, `\r` from valid phone number separators
  - _Requirements: 3.7, 3.8_

- [ ] 19. Add unit tests for false-positive prevention
  - `test_extract_contacts_rejects_bare_numbers` — "10", "555", "page 12" → empty
  - `test_extract_contacts_rejects_newline_separated` — "(1)\n1" → empty
  - Verify existing international phone tests still pass
  - _Requirements: 3.7, 3.8_

- [ ] 20. Run full test suite and verify
  - `python -m pytest tests/ -v`
  - All existing and new tests pass
  - _Requirements: all_
