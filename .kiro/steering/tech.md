# Tech Stack

## Runtime

- **Python 3.14** (developed and tested on Windows)
- Package manager: pip (see `requirements.txt`)

## Frameworks & libraries

| Library | Version | Purpose |
|---------|---------|---------|
| `fastapi` | ≥ 0.115.0 | Web framework, routing, OpenAPI docs |
| `uvicorn` | ≥ 0.30.0 | ASGI server for local dev |
| `pydantic` | v2 (bundled with FastAPI) | Request/response models, validation |
| `pdfplumber` | ≥ 0.11.0 | PDF text, metadata, and table extraction |
| `python-multipart` | ≥ 0.0.9 | Multipart form parsing (file uploads) |
| `pytest` | ≥ 8.0.0 | Test runner |
| `httpx` | ≥ 0.27.0 | HTTP client (used via TestClient) |
| `fpdf2` | test-only | Generate test PDF fixtures |
| `pypdf` | test-only | Generate encrypted test PDFs |

## Code style

- Formatter: **ruff** (`charliermarsh.ruff` VS Code extension)
- Organize imports on save (explicit).
- No comments unless a deviation from the obvious needs explanation.
- Type hints on all public function signatures.
- Python 3.10+ union syntax (`str | None`, not `Optional[str]`).

## Environment variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `MAX_FILE_SIZE_BYTES` | `1048576` (1 MB) | Maximum accepted PDF upload size |

## Error convention

- All HTTP error responses use `{"error": "<message>"}` at the top level.
- A global `HTTPException` handler in `app/main.py` wraps string details into
  this format; dict details pass through unchanged.
- Unhandled exceptions log the full traceback and return
  `{"error": "Internal server error"}` (500).

## Testing convention

- Test runner: `pytest` (run from repo root: `python -m pytest tests/`).
- Test HTTP client: `fastapi.testclient.TestClient` over `httpx`.
- PDF fixtures live in `tests/fixtures/` and are regenerated via
  `python tests/generate_fixtures.py`.
- Test files follow `test_<module>.py` naming; no `unittest.TestCase` subclassing.
