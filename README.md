# AI-Driven Development Crash Course

A hands-on crash course in **Spec-Driven Development (SDD)** using [AWS Kiro](https://aws.amazon.com/kiro/) — an agentic IDE where the specification, not the code, is the source of truth.

The course project is a **PDF-to-JSON Converter** REST API built with FastAPI, demonstrating the full SDD workflow: requirements → design → tasks → implementation → tested.

## Project: PDF-to-JSON Converter

A REST API that converts PDF documents to structured JSON — extracting text, metadata, tables, contacts, links, titles, and keywords.

### API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/convert` | Upload a PDF (multipart), receive JSON with metadata, text, tables, contacts, links, titles, and keywords |

### Response Schema

```json
{
  "metadata": {
    "filename": "report.pdf",
    "page_count": 3,
    "file_size_bytes": 45000,
    "title": null,
    "author": "Jane Doe"
  },
  "content": [
    { "page": 1, "text": "Page one text...", "title": "Annual Report" },
    { "page": 2, "text": "Page two text...", "title": null }
  ],
  "tables": [
    { "page": 1, "table_index": 0, "rows": [["Name", "Age"], ["Alice", "30"]] }
  ],
  "contacts": ["(555) 123-4567", "+1-800-555-0199"],
  "links": ["https://example.com", "mailto:user@example.com"],
  "keywords": [
    { "word": "report", "count": 5 },
    { "word": "annual", "count": 2 }
  ]
}
```

## Quick Start

### Prerequisites

- Python 3.14+
- pip

### Setup

```bash
# Option 1: Using PowerShell (Windows)
.\tasks.ps1 venv

# Option 2: Using Make (requires make, e.g., Git Bash or WSL)
make venv
```

### Run

```bash
# Option 1: PowerShell
.\tasks.ps1 dev

# Option 2: Make
make dev
```

Open http://localhost:8000/docs for interactive API docs.

### Test

```bash
# Option 1: PowerShell
.\tasks.ps1 fixtures
.\tasks.ps1 test

# Option 2: Make
make fixtures
make test
```

## Available Commands

| Command | Description |
|---------|-------------|
| `venv` | Create virtual environment and install dependencies |
| `install` | Install/update dependencies only |
| `run` | Start the app with uvicorn |
| `dev` | Start the app in development mode (auto-reload) |
| `test` | Run all tests |
| `test-verbose` | Run all tests with verbose output |
| `fixtures` | Regenerate test PDF fixtures |
| `clean` | Remove cache and build artifacts |

## Spec-Driven Development Workflow

This project follows Kiro's SDD methodology:

```text
Requirements  →  Design  →  Tasks  →  Implementation
```

All spec artifacts live under `.kiro/specs/`:

| Spec | Directory | Purpose |
|------|-----------|---------|
| PDF-to-JSON Converter | `.kiro/specs/pdf-to-json-converter/` | Core PDF extraction feature |
| Content Extraction | `.kiro/specs/content-extraction/` | Contacts, links, titles, keywords |

### Steering

Project-wide conventions that guide every spec are stored in `.kiro/steering/`:

| File | Purpose |
|------|---------|
| `product.md` | What the product is and who it's for |
| `tech.md` | Stack, libraries, conventions, constraints |
| `structure.md` | Directory layout, module boundaries |

## Project Structure

```text
app/
├── main.py                  # App factory, middleware, error handlers
├── models.py                # Pydantic schemas
├── routes/
│   └── convert.py           # POST /convert endpoint
├── services/
│   ├── validators.py        # Input validation (file presence, size, PDF magic)
│   └── pdf_service.py       # PDF processing orchestration
└── extractors/
    ├── text.py              # Per-page text + title extraction
    ├── metadata.py          # PDF info-dictionary extraction
    ├── tables.py            # Table extraction
    ├── contacts.py          # Phone number extraction
    ├── links.py             # URL + hyperlink annotation extraction
    └── keywords.py          # Keyword frequency extraction

tests/
├── conftest.py              # Shared fixtures
├── test_convert.py          # Integration tests
├── test_content.py          # Content extraction tests
└── generate_fixtures.py     # Test PDF generator

.kiro/
├── steering/                # Project-wide conventions
└── specs/                   # Feature specs (one folder per feature)

run.py                       # Entry point
requirements.txt             # Dependencies
Makefile                     # Make commands (Linux/macOS/Git Bash)
tasks.ps1                    # PowerShell commands (Windows)
```

## Tech Stack

| Library | Purpose |
|---------|---------|
| FastAPI | Web framework |
| Uvicorn | ASGI server |
| pdfplumber | PDF text, metadata, and table extraction |
| Pydantic | Data validation and serialization |
| Pytest | Testing |
| httpx | HTTP client (test layer) |

## Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `MAX_FILE_SIZE_BYTES` | `1048576` (1 MB) | Maximum upload size |

## License

This project is for educational purposes as part of the AI-Driven Development crash course.
