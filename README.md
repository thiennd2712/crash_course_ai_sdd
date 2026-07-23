# AI-Driven Development Crash Course

A hands-on crash course in **Spec-Driven Development (SDD)** using [AWS Kiro](https://aws.amazon.com/kiro/) — an agentic IDE where the specification, not the code, is the source of truth.

The course project is a **PDF-to-JSON Converter** REST API built with FastAPI, demonstrating the full SDD workflow: requirements → design → tasks → implementation → tested.

## Project: PDF-to-JSON Converter

A REST API that converts PDF documents to structured JSON — extracting text, metadata, and tables.

### API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/convert` | Upload a PDF (multipart), receive JSON with metadata, text, and tables |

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
  "text": [
    { "page": 1, "content": "Page one text..." },
    { "page": 2, "content": "Page two text..." }
  ],
  "tables": [
    { "page": 1, "table_index": 0, "rows": [["Name", "Age"], ["Alice", "30"]] }
  ]
}
```

## Quick Start

### Prerequisites

- Python 3.14+
- pip

### Setup

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

### Run

```bash
uvicorn run:app --reload
```

Open http://localhost:8000/docs for interactive API docs.

### Test

```bash
# Generate test PDF fixtures
python tests/generate_fixtures.py

# Run tests
python -m pytest tests/
```

## Spec-Driven Development Workflow

This project follows Kiro's SDD methodology:

```text
Requirements  →  Design  →  Tasks  →  Implementation
```

All spec artifacts live under `.kiro/specs/pdf-to-json-converter/`:

| Artifact | File | Purpose |
|----------|------|---------|
| Requirements | `requirements.md` | User stories with EARS acceptance criteria |
| Design | `design.md` | Architecture, data flow, APIs, error handling |
| Tasks | `tasks.md` | Implementation checklist with requirement traceability |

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
├── main.py              # App factory, middleware, error handlers
├── models.py            # Pydantic schemas
├── routes/
│   └── convert.py       # POST /convert endpoint
├── services/
│   ├── validators.py    # Input validation (file presence, size, PDF magic)
│   └── pdf_service.py   # PDF processing orchestration
└── extractors/
    ├── text.py          # Per-page text extraction
    ├── metadata.py      # PDF info-dictionary extraction
    └── tables.py        # Table extraction

tests/
├── conftest.py          # Shared fixtures
├── test_convert.py      # Integration tests
└── generate_fixtures.py # Test PDF generator

.kiro/
├── steering/            # Project-wide conventions
└── specs/               # Feature specs (one folder per feature)

run.py                   # Entry point
requirements.txt         # Dependencies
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
