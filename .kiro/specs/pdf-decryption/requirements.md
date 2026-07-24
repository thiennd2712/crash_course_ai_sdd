# PDF Decryption — Requirements

## Overview

Extend `POST /convert` to accept an optional `password` form field. Encrypted
PDFs can now be processed if the correct password is supplied. Unencrypted PDFs
continue to work as before, silently ignoring any password field. Workflow
variant: **Requirements-First**.

---

## Requirement 1: Optional password form field

**User story:** As a developer integrating with the API, I want to include an
optional password with my PDF upload so that I can process password-protected
documents.

**Acceptance criteria:**
1.1. THE SYSTEM SHALL accept an optional `password` form field (string) in the
    `multipart/form-data` request alongside the `file` field.
1.2. THE SYSTEM SHALL treat the `password` field as optional; absence of the
    field SHALL NOT cause an error.

## Requirement 2: Unencrypted PDF — behavior unchanged

**User story:** As a developer currently using the API, I want my existing
integration to continue working without modification so that this feature is an
additive improvement.

**Acceptance criteria:**
2.1. WHEN a valid unencrypted PDF is uploaded THE SYSTEM SHALL convert it and
    return HTTP 200 with the standard `ConvertResponse` body, regardless of
    whether a `password` field is present.
2.2. THE SYSTEM SHALL silently ignore the `password` field when the PDF is
    unencrypted.

## Requirement 3: Encrypted PDF with correct password

**User story:** As a developer, I want to submit an encrypted PDF with the
correct password so that I can extract text, metadata, and tables from
protected documents.

**Acceptance criteria:**
3.1. WHEN an encrypted PDF is uploaded with a `password` field AND the password
    is correct THE SYSTEM SHALL decrypt the PDF and return HTTP 200 with the
    standard `ConvertResponse` body.
3.2. THE SYSTEM SHALL produce a response identical in structure to an equivalent
    unencrypted PDF — `metadata`, `text`, and `tables` fields unchanged.

## Requirement 4: Encrypted PDF without password

**User story:** As a developer, I want a clear, actionable error when I upload
an encrypted PDF without a password so that I know exactly what I need to fix.

**Acceptance criteria:**
4.1. IF an uploaded PDF is encrypted AND the `password` field is absent or empty
    THEN THE SYSTEM SHALL return HTTP 400 with
    `{"error": "PDF is encrypted. Please provide a password."}`.

## Requirement 5: Encrypted PDF with wrong password

**User story:** As a developer, I want a distinct error (different status code)
when the password is wrong so that my code can differentiate "no password" from
"bad password" and prompt the user appropriately.

**Acceptance criteria:**
5.1. IF an uploaded PDF is encrypted AND the `password` field is present but
    incorrect THEN THE SYSTEM SHALL return HTTP 401 with
    `{"error": "Incorrect password"}`.

## Requirement 6: Backward compatibility

**User story:** As a product owner, I want zero regression on existing
functionality so that current consumers are unaffected.

**Acceptance criteria:**
6.1. THE SYSTEM SHALL pass all existing integration tests without modification
    (no-password upload, non-PDF rejection, oversized rejection, zero-page,
    text extraction, table extraction, metadata, existing encrypted-PDF
    rejection without a password field).
6.2. THE SYSTEM SHALL NOT change the `ConvertResponse` or `ErrorResponse`
    JSON schema.
6.3. THE SYSTEM SHALL NOT log the password value in any form (plaintext,
    encoded, or hashed).

---

## Edge cases

| Edge case | Expected behavior |
|-----------|-------------------|
| Empty password string (`""`) | Treated identically to absent password — HTTP 400 with password-required error for encrypted PDFs |
| Password field name misspelled (e.g., `pass` not `password`) | Treated as absent password (unknown form fields are ignored) |
| Corrupted encrypted PDF with correct password | Return HTTP 400 with `"Failed to read PDF"` |
| Oversized encrypted PDF (exceeds `MAX_FILE_SIZE_BYTES`) | Return HTTP 413 with `"File too large"` (size check runs before decryption attempt) |
| Concurrent requests with different passwords | Each request processed independently; passwords SHALL NOT leak between requests |
| Encrypted PDF with non-ASCII password characters | Password SHALL be accepted as a UTF-8 string; decryption SHALL succeed if the password bytes match the encryption key |
