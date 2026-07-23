# Project Structure

## Directory layout

```text
app/
├── __init__.py          # empty package marker
├── main.py              # create_app() factory, middleware, handlers, health endpoint
├── models.py            # all Pydantic models (requests, responses, error schemas)
├── routes/
│   ├── __init__.py
│   └── convert.py       # one router per feature; POST /convert
├── services/
│   ├── __init__.py
│   ├── validators.py    # per-request input checks (file presence, size, PDF magic)
│   └── pdf_service.py   # orchestration: open PDF, call extractors, compose response
└── extractors/
    ├── __init__.py
    ├── text.py          # extract_text(pdf) → list[TextEntry]
    ├── metadata.py      # extract_metadata(pdf, filename, size) → MetadataResponse
    └── tables.py        # extract_tables(pdf) → list[TableEntry]

tests/
├── __init__.py
├── conftest.py          # shared pytest fixtures (TestClient, PDF paths)
├── test_convert.py      # integration tests for POST /convert
├── generate_fixtures.py # utility: regenerate test PDFs under fixtures/
└── fixtures/            # .gitignore this; files are generated
    ├── text.pdf
    ├── zero_page.pdf
    ├── table.pdf
    ├── image_only.pdf
    ├── encrypted.pdf
    └── not_a_pdf.txt

run.py                   # entry point: creates app via create_app()
requirements.txt         # pip dependencies (runtime + test)
```

## Module boundaries

- **routes/** — HTTP layer only. Accept input, delegate to services, return
  response. No business logic.
- **services/** — application logic and orchestration. May raise
  `HTTPException`. Validators are reusable across routes.
- **extractors/** — stateless, pure functions that take a `pdfplumber.PDF` and
  return typed data. No HTTP awareness.
- **models.py** — shared Pydantic schemas used by routes, services, and
  extractors. No logic, only type definitions.

## Adding a new feature

1. Create a new spec under `.kiro/specs/<feature-name>/` using the SKILL
   workflow (requirements → design → tasks → implement).
2. Add a new router file in `app/routes/` (e.g., `app/routes/ocr.py`) and
   register it in `app/main.py`.
3. Add service and extractor modules under their respective packages.
4. Add tests in `tests/test_<feature>.py`; if needed, add test fixtures to
   `tests/fixtures/` via `generate_fixtures.py` or manually.

## `.kiro/` conventions

- `.kiro/steering/` — project-wide knowledge (these files). Shared across all
  specs.
- `.kiro/specs/<feature>/` — one folder per feature spec, containing
  `requirements.md`, `design.md`, `tasks.md`.
- Version-control `.kiro/` with the repo; the spec is the source of truth.
