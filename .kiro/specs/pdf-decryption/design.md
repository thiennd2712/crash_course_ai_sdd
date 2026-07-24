# PDF Decryption — Design

## Architecture

The password flows as an optional form field through the route → service. The
service opens the PDF without a password first; if it fails with an encryption
error, it either asks for a password (none given) or retries with the provided
password. No new components — changes are localized to the route and the
service.

```text
Client
  │  POST /convert (multipart/form-data: file + optional password)
  ▼
FastAPI Router ──→ Input Validator (presence, size, magic bytes)
  │                    │ reject → HTTP 400 / 413
  │  pass              ▼
  │  (file + password)
  └──────────────→ PDF Service
                      │
                      ├─ 1. Try open without password ──→ success? → extract & return 200
                      │                                          failure (encrypted)?
                      ├─ 2. No password provided? ──→ 400
                      └─ 3. Password provided?
                              ├─ try open with password ──→ success? → extract & return 200
                              └─ failure? ──→ 401 "Incorrect password"
```

## Components

| Module | Change |
|--------|--------|
| `app/routes/convert.py` | Add `password: str \| None = Form(None)` parameter; add 401 to response docs |
| `app/services/pdf_service.py` | Accept `password` argument; restructure open logic with retry-on-encryption flow |
| `app/models.py` | **No change** — response schemas unchanged |
| `app/services/validators.py` | **No change** — password is not validated here |
| `app/extractors/*` | **No change** — stateless extractors are password-agnostic |

## Data flow / sequence

1. Client sends `POST /convert` with `file` (PDF) and optional `password` form field.
2. Validator checks file presence, size, magic bytes — fast-fail unchanged.
3. Service reads raw bytes, strips the password, tries `pdfplumber.open(bytes)` without password.
4. If success → extract text/metadata/tables, return 200 (password silently ignored, matching requirement 2.2).
5. If `PdfminerException` with encryption context:
   - No password / empty string → HTTP 400 `"PDF is encrypted. Please provide a password."`
   - Password present → retry `pdfplumber.open(bytes, password=password)`:
     - Success → extract and return 200
     - Any failure → HTTP 401 `"Incorrect password"`
6. Non-encryption `PdfminerException` (corrupted PDF) → HTTP 400 `"Failed to read PDF"` (unchanged).

## APIs / interfaces

### `POST /convert`

```
Request (multipart/form-data):
  file:       UploadFile  (required) — PDF file, up to 1 MB
  password:   string      (optional) — decryption password for encrypted PDFs

Success (200):  ConvertResponse JSON  (unchanged schema)
Error (400):    ErrorResponse          (validation, corrupted, encrypted-no-password)
Error (401):    ErrorResponse          (wrong password)
Error (413):    ErrorResponse          (file too large)
```

## Error handling

| Scenario | Status | Error message |
|----------|--------|---------------|
| No file / wrong MIME / wrong magic bytes | 400 | `"No file provided"` / `"File is not a valid PDF"` (unchanged) |
| File too large | 413 | `"File too large"` (unchanged) |
| Corrupted PDF | 400 | `"Failed to read PDF"` (unchanged) |
| Encrypted, no password | 400 | `"PDF is encrypted. Please provide a password."` |
| Encrypted, wrong password | 401 | `"Incorrect password"` |
| Unhandled exception | 500 | `"Internal server error"` (unchanged, via global handler) |

## Security

- Password is **never logged** at any log level.
- Password is consumed from the form field and passed directly to `pdfplumber.open()` — never persisted to disk or stored in memory beyond the request lifetime.
- The `_is_encrypted()` helper inspects exception class names only; the password string is never examined or stored by this check.

## Testing strategy

| Level | Test | Requirements |
|-------|------|-------------|
| Integration | Encrypted PDF + correct password → 200, valid `ConvertResponse` body | 3.1, 3.2 |
| Integration | Encrypted PDF + wrong password → 401, `"Incorrect password"` | 5.1 |
| Integration | Encrypted PDF + no password field → 400, `"PDF is encrypted..."` | 4.1 |
| Integration | Encrypted PDF + empty password → 400 | 4.1 (edge) |
| Integration | Unencrypted PDF + password → 200 (password silently ignored) | 2.1, 2.2 |
| Integration | Unencrypted PDF + no password → 200 (existing test, unchanged) | 6.1 |
| Regression | All existing tests pass without modification | 6.1, 6.2 |

Test fixture: the existing `tests/fixtures/encrypted.pdf` (password `"password123"`)
from `tests/generate_fixtures.py:63-71` is sufficient.
