# PDF-to-JSON Converter — Tasks

> Status: new

## Wave 1 — Foundation (no dependencies)

- [ ] 1. Project scaffolding
  - Create `app/` package with `main.py`, `routes/`, `services/`, `extractors/`
  - Create `tests/` package with `conftest.py` and `fixtures/` directory
  - Create `requirements.txt` with `fastapi`, `uvicorn`, `pdfplumber`, `python-multipart`, `httpx`
  - FastAPI app factory with CORS middleware and a `GET /health` endpoint returning `{"status": "ok"}`
  - _Requirements: 7.1_

- [ ] 2. Pydantic response models (`app/models.py`)
  - `TextEntry(page: int, content: str)`
  - `TableEntry(page: int, table_index: int, rows: list[list[str]])`
  - `MetadataResponse` with all fields from requirement 4 (`filename`, `page_count`, `file_size_bytes`, `title`, `author`, `subject`, `creator`, `producer`, `creation_date`, `modification_date` — all optional except first three)
  - `ConvertResponse(metadata: MetadataResponse, text: list[TextEntry], tables: list[TableEntry])`
  - `ErrorResponse(error: str)`
  - _Requirements: 4.1, 4.2, 7.1, 7.2_

- [ ] 3. Input validator (`app/services/validators.py`)
  - `validate_file_present(file)` — raises 400 if None
  - `validate_pdf(file)` — checks Content-Type header and `%PDF-` magic bytes at byte offset 0; raises 400 if neither passes
  - `validate_file_size(file, max_bytes)` — reads `MAX_FILE_SIZE_BYTES` from env (default 1 MB); raises 413 if exceeded
  - `validate_upload(file)` — composite that runs all three checks
  - _Requirements: 2.1, 2.2, 2.3_

## Wave 2 — Extractors (depends on task 2)

- [ ] 4. Text extractor (`app/extractors/text.py`)
  - `extract_text(pdf: pdfplumber.PDF) -> list[TextEntry]`
  - Iterates all pages, calls `.extract_text()` per page
  - Returns empty string for pages with no extractable text
  - Unit tests with a 2-page text fixture and an image-only fixture
  - _Requirements: 3.1, 3.2, 3.3_

- [ ] 5. Metadata extractor (`app/extractors/metadata.py`)
  - `extract_metadata(pdf: pdfplumber.PDF, filename: str, file_size_bytes: int) -> MetadataResponse`
  - Reads page count, info dict keys, sets absent fields to `None`
  - Unit tests with PDFs having full, partial, and no metadata
  - _Requirements: 4.1, 4.2_

- [ ] 6. Table extractor (`app/extractors/tables.py`)
  - `extract_tables(pdf: pdfplumber.PDF) -> list[TableEntry]`
  - Calls `.extract_tables()` per page, builds `TableEntry` with page + table_index
  - Returns empty list when no tables found
  - Unit tests with table-containing and table-free fixtures
  - _Requirements: 5.1, 5.2_

## Wave 3 — Service & endpoint (depends on tasks 2–6)

- [ ] 7. PDF service (`app/services/pdf_service.py`)
  - `convert_pdf(file: UploadFile) -> ConvertResponse`
  - Opens PDF with `pdfplumber.open()` in a context manager
  - Calls all three extractors and composes `ConvertResponse`
  - Catches `pdfplumber` exceptions and maps to `HTTPException` (corrupted → 400, encrypted → 400, generic → 500)
  - DOES NOT extract or return image data
  - _Requirements: 1.1, 6.1_

- [ ] 8. `POST /convert` endpoint (`app/routes/convert.py`)
  - Accepts `multipart/form-data` with `file: UploadFile`
  - Calls `validate_upload()` then `convert_pdf()`
  - Returns JSON `ConvertResponse` via Pydantic serialization
  - Registers the route on the FastAPI app
  - _Requirements: 1.1, 1.2, 7.2_

## Wave 4 — Testing & edge cases (depends on tasks 7–8)

- [ ] 9. Integration tests (`tests/test_convert.py`)
  - `POST /convert` with valid text-only PDF → 200, verify schema
  - `POST /convert` with PDF containing tables → 200, verify table extraction
  - `POST /convert` with empty PDF (0 pages) → 200, `page_count: 0`, empty arrays
  - `POST /convert` without file → 400, `"No file provided"`
  - `POST /convert` with non-PDF file → 400, `"File is not a valid PDF"`
  - `POST /convert` with oversized file → 413, `"File too large"`
  - `POST /convert` with corrupted PDF → 400, `"Failed to read PDF"`
  - `POST /convert` with encrypted PDF → 400, `"Encrypted PDFs are not supported"`
  - `POST /convert` with malformed multipart → 400, `"Invalid request format"`
  - Test concurrent requests do not interfere
  - Test Unicode text is preserved as valid UTF-8
  - Create minimal PDF fixtures in `tests/fixtures/`
  - _Requirements: all_

- [ ] 10. Config & edge case hardening
  - `MAX_FILE_SIZE_BYTES` env var with 1 MB default, read via `os.getenv`
  - Global exception handler for unhandled errors → 500 `{"error": "Internal server error"}`
  - Logging setup (structured JSON logs for errors, INFO for requests)
  - _Requirements: 2.3, edge cases_
