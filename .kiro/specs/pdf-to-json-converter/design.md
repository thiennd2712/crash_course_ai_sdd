# PDF-to-JSON Converter — Design

## Architecture

A single-service, single-endpoint REST API. The HTTP layer (FastAPI) receives
the upload, validates it, and delegates to a PDF service that orchestrates
three extractors (text, metadata, tables). The response model serializes
directly to JSON.

```text
Client
  │  POST /convert (multipart/form-data)
  ▼
FastAPI Router ──→ Input Validator (MIME, magic bytes, size)
  │                    │ reject → HTTP 400 / 413
  │  pass              ▼
  └──────────────→ PDF Service
                      │
          ┌───────────┼───────────┐
          ▼           ▼           ▼
    Text Extractor  Metadata    Table Extractor
    (pdfplumber)    Extractor   (pdfplumber)
          │           │           │
          └───────────┼───────────┘
                      ▼
              ConvertResponse (Pydantic)
                      │
                      ▼
              JSON 200 Response
```

## Components

| Module / unit | Responsibility |
|---------------|----------------|
| `app/main.py` | FastAPI application factory, middleware, startup |
| `app/routes/convert.py` | `POST /convert` endpoint definition |
| `app/services/pdf_service.py` | Orchestrates extraction, opens PDF, coordinates extractors |
| `app/services/validators.py` | File validation: MIME type, PDF magic bytes, file size |
| `app/extractors/text.py` | Per-page text extraction via pdfplumber |
| `app/extractors/metadata.py` | Document metadata (pages, info dict, file size, filename) |
| `app/extractors/tables.py` | Table detection and extraction per page |
| `app/models.py` | Pydantic request/response schemas |

## Technology choices

| Choice | Rationale |
|--------|-----------|
| **FastAPI** | Async, modern Python web framework; native multipart support; auto-generated OpenAPI docs; uses Pydantic for validation |
| **pdfplumber** | Accurate text extraction, built-in table detection, per-page API, MIT license |
| **Pydantic v2** | Response serialization, input validation, JSON schema generation |
| **Python 3.11+** | Fast startup, good async support |
| **pytest + httpx** | Unit and integration testing |

## Data flow / sequence

1. Client sends `POST /convert` with `multipart/form-data` (field `file`).
2. FastAPI reads the uploaded file into memory as `UploadFile`.
3. `InputValidator` checks:
   - File is present → else 400.
   - `Content-Type` header is `application/pdf` OR file starts with `%PDF-` magic bytes → else 400.
   - File size ≤ `MAX_FILE_SIZE_BYTES` (default 1 MB) → else 413.
4. `PdfService` opens the PDF via `pdfplumber.open()` in a context manager.
5. `TextExtractor` iterates pages, extracts `.extract_text()` per page → `List[TextEntry]`.
6. `MetadataExtractor` reads `.pages` length, `.metadata` dict, file size, filename → `MetadataResponse`.
7. `TableExtractor` calls `.extract_tables()` per page → `List[TableEntry]`.
8. Results composed into `ConvertResponse` and returned as JSON.

## Data models

**ConvertResponse** (top-level)
```python
class TextEntry(BaseModel):
    page: int           # 1-indexed
    content: str        # extracted text (empty string if none)

class TableEntry(BaseModel):
    page: int           # 1-indexed
    table_index: int    # 0-indexed within the page
    rows: list[list[str]]  # rows × cells

class MetadataResponse(BaseModel):
    filename: str
    page_count: int
    file_size_bytes: int
    title: str | None
    author: str | None
    subject: str | None
    creator: str | None
    producer: str | None
    creation_date: str | None
    modification_date: str | None

class ConvertResponse(BaseModel):
    metadata: MetadataResponse
    text: list[TextEntry]
    tables: list[TableEntry]
```

**ErrorResponse**
```python
class ErrorResponse(BaseModel):
    error: str
```

## APIs / interfaces

### `POST /convert`

- **Request:** `multipart/form-data`
  - `file` (required): PDF file, up to 1 MB.

- **Success response** (200):
  ```json
  {
    "metadata": {
      "filename": "report.pdf",
      "page_count": 3,
      "file_size_bytes": 1048576,
      "title": "Annual Report",
      "author": null,
      "subject": null,
      "creator": "Word",
      "producer": "macOS Quartz PDFContext",
      "creation_date": "2025-01-15T10:30:00",
      "modification_date": "2025-01-15T10:30:00"
    },
    "text": [
      {"page": 1, "content": "Page one text..."},
      {"page": 2, "content": ""},
      {"page": 3, "content": "Page three text..."}
    ],
    "tables": [
      {"page": 1, "table_index": 0, "rows": [["Name", "Age"], ["Alice", "30"]]}
    ]
  }
  ```

- **Error responses:**
  | Code | Body | Trigger |
  |------|------|---------|
  | 400 | `{"error": "No file provided"}` | Missing `file` field |
  | 400 | `{"error": "File is not a valid PDF"}` | Wrong MIME or magic bytes |
  | 400 | `{"error": "Failed to read PDF"}` | Corrupted / unreadable file |
  | 400 | `{"error": "Encrypted PDFs are not supported"}` | Password-protected PDF |
  | 400 | `{"error": "Invalid request format"}` | Malformed multipart body |
  | 413 | `{"error": "File too large"}` | Exceeds `MAX_FILE_SIZE_BYTES` |

## Error handling

- `pdfplumber` exceptions (corrupted PDF, encrypted PDF) are caught in
  `PdfService` and mapped to appropriate HTTP error responses.
- Unexpected internal errors (e.g., memory exhaustion) return HTTP 500 with a
  generic `{"error": "Internal server error"}` — the raw exception is logged
  but never exposed.
- Validation runs before PDF parsing to fail fast on obviously invalid input.

## Testing strategy

| Level | What | Coverage target |
|-------|------|-----------------|
| Unit | `InputValidator` — MIME check, magic bytes, size enforcement | Requirements 2.1–2.3 |
| Unit | `TextExtractor` — single-page, multi-page, image-only pages | Requirements 3.1–3.3 |
| Unit | `MetadataExtractor` — full metadata, partial metadata, null fields | Requirements 4.1–4.2 |
| Unit | `TableExtractor` — tables present, no tables, mixed pages | Requirements 5.1–5.2 |
| Integration | `POST /convert` with real PDF fixtures (text-only, with-tables, empty, corrupted, encrypted) | All requirements |
| Integration | Response schema validation via Pydantic / JSON Schema | Requirement 7.1–7.2 |
| Property-based | Generative PDF inputs to verify no crash, always-valid JSON schema, image exclusion | Requirement 6.1 |

Test fixtures are small PDFs (< 50 KB) stored in `tests/fixtures/`.

## Configuration

| Env variable | Default | Description |
|-------------|---------|-------------|
| `MAX_FILE_SIZE_BYTES` | `1048576` (1 MB) | Maximum accepted upload size |
