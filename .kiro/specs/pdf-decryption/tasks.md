# PDF Decryption — Tasks

> Status: implemented. Checked tasks are done; unchecked remain.

## Wave 1 — Core logic & route (no dependencies)

- [x] 1. Update `convert_pdf` in `app/services/pdf_service.py` to accept and handle password
  - Accept optional `password: str | None` parameter
  - Try `pdfplumber.open()` without password first
  - If encryption error and no password → HTTP 400 `"PDF is encrypted. Please provide a password."`
  - If encryption error and password given → retry with password
    - Success → convert normally
    - Failure → HTTP 401 `"Incorrect password"`
  - Non-encryption errors still return 400 `"Failed to read PDF"`
  - Password is never logged
  - _Requirements: 3.1, 4.1, 5.1, 6.3_

- [x] 2. Update `POST /convert` in `app/routes/convert.py` to accept password form field
  - Add `password: str | None = Form(None)` parameter
  - Import `Form` from `fastapi`
  - Pass password to `convert_pdf(file, password)`
  - Add 401 to `responses` documentation
  - _Requirements: 1.1, 1.2_

## Wave 2 — Tests (depends on tasks 1–2)

- [x] 3. Add integration tests for decryption scenarios
  - Encrypted PDF + correct password → 200 with valid `ConvertResponse`
  - Encrypted PDF + wrong password → 401 `"Incorrect password"`
  - Encrypted PDF + no password field → 400 `"PDF is encrypted. Please provide a password."`
  - Encrypted PDF + empty password string → 400
  - Unencrypted PDF + password → 200 (password silently ignored)
  - _Requirements: 2.1, 2.2, 3.1, 3.2, 4.1, 5.1_

- [x] 4. Verify all existing tests pass unchanged
  - Run `python -m pytest tests/ -v` with full pass
  - _Requirements: 6.1, 6.2_

## Wave 3 — Spec sync (depends on task 1)

- [x] 5. Update `.kiro/steering/product.md`
  - Remove "Encrypted / password-protected PDFs (rejected with 400)" from out-of-scope
  - _Requirements: 6.2_

- [x] 6. Add encrypted PDF fixture with text content and verify decrypted content matches
  - Modify `_make_encrypted_pdf()` to produce PDF with text (not blank page) via fpdf → pypdf encrypt
  - Regenerate `tests/fixtures/encrypted.pdf`
  - Add assertion in `test_encrypted_pdf_with_correct_password_returns_200` that decrypted text matches original content
  - _Requirements: 3.2_
