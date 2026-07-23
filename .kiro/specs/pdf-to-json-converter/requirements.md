# PDF-to-JSON Converter — Requirements

## Overview

A REST API endpoint (`POST /convert`) that accepts a PDF upload and returns a
structured JSON response containing extracted text, document metadata, and
tables. Images are explicitly excluded from this phase and deferred to a future
iteration. Workflow variant: **Requirements-First**.

---

## Requirement 1: PDF upload and basic conversion

**User story:** As a developer integrating with the API, I want to upload a PDF
and receive a structured JSON response so that I can programmatically consume
document content.

**Acceptance criteria:**
1. WHEN a user sends `POST /convert` with a valid PDF file THE SYSTEM SHALL
   respond with HTTP 200 and a JSON body containing extracted text, metadata,
   and tables.
2. WHEN a user sends `POST /convert` THE SYSTEM SHALL accept the request as
   `multipart/form-data` with a field named `file` carrying the PDF.

---

## Requirement 2: Input validation

**User story:** As a developer, I want clear error messages for invalid input
so that I can debug integration issues quickly.

**Acceptance criteria:**
1. IF the uploaded file is not a PDF (incorrect MIME type or invalid PDF magic
   bytes) THEN THE SYSTEM SHALL return HTTP 400 with a JSON error body
   `{"error": "File is not a valid PDF"}`.
2. IF no file is attached to the request THEN THE SYSTEM SHALL return HTTP 400
   with a JSON error body `{"error": "No file provided"}`.
3. IF the uploaded file exceeds the maximum allowed size (1 MB, configurable
   via `MAX_FILE_SIZE_BYTES`) THEN THE SYSTEM SHALL return HTTP 413 with a
   JSON error body `{"error": "File too large"}`.

---

## Requirement 3: Text extraction

**User story:** As a developer, I want extracted text from every page so that I
can index, search, or process the document content.

**Acceptance criteria:**
1. WHEN a valid PDF is uploaded THE SYSTEM SHALL extract text content from
   every page and include it in the response under a `text` array.
2. THE SYSTEM SHALL preserve page boundaries: each entry in the `text` array
   SHALL have `page` (1-indexed integer) and `content` (string) fields.
3. IF a page contains no extractable text (e.g., scanned image-only PDF) THEN
   THE SYSTEM SHALL return an empty string for that page's `content`.

---

## Requirement 4: Document metadata extraction

**User story:** As a developer, I want document metadata (page count, author,
title, etc.) so that I can categorize and organize uploaded documents.

**Acceptance criteria:**
1. WHEN a valid PDF is uploaded THE SYSTEM SHALL extract and return at minimum:
   `filename` (string), `page_count` (integer), `file_size_bytes` (integer),
   and any available PDF info-dictionary fields (`title`, `author`, `subject`,
   `creator`, `producer`, `creation_date`, `modification_date`).
2. IF a specific metadata field is absent from the PDF THEN THE SYSTEM SHALL
   return `null` for that field.

---

## Requirement 5: Table extraction

**User story:** As a developer, I want extracted tables as structured arrays so
that I can process tabular data from PDFs programmatically.

**Acceptance criteria:**
1. WHEN a valid PDF is uploaded and contains tables THE SYSTEM SHALL extract
   each table and return it in the `tables` array with the fields `page`
   (integer, 1-indexed), `table_index` (integer, 0-indexed per page), and
   `rows` (array of string arrays representing rows × cells).
2. IF the uploaded PDF contains no tables THEN THE SYSTEM SHALL return an empty
   list for the `tables` field.

---

## Requirement 6: Image handling (deferred)

**User story:** As a product owner, I want images explicitly excluded from the
current phase so that the initial release stays scoped and images can be
addressed in a future iteration.

**Acceptance criteria:**
1. THE SYSTEM SHALL NOT extract, process, or return image data in the response.

---

## Requirement 7: Response schema

**User story:** As a developer, I want a consistent, well-documented JSON
schema so that I can parse the response reliably with any JSON-capable client.

**Acceptance criteria:**
1. THE SYSTEM SHALL return every successful response with the following
   top-level structure:
   ```json
   {
     "metadata": { ... },
     "text": [ { "page": 1, "content": "..." } ],
     "tables": [ { "page": 1, "table_index": 0, "rows": [["cell"]] } ]
   }
   ```
2. THE SYSTEM SHALL set the `Content-Type` response header to
   `application/json`.

---

## Edge cases

| Edge case | Expected behavior |
|-----------|-------------------|
| Corrupted PDF (valid extension but unreadable file content) | Return HTTP 400 with `{"error": "Failed to read PDF"}` |
| Empty PDF (0 pages) | Return HTTP 200 with `page_count: 0`, empty `text` and `tables` arrays |
| Password-protected / encrypted PDF | Return HTTP 400 with `{"error": "Encrypted PDFs are not supported"}` |
| PDF with mixed page orientations | Extract text and tables normally; orientation does not affect extraction |
| Very large PDF (many pages / large file) | Process within a reasonable time or return HTTP 413 if above the size cap |
| Concurrent upload requests | Each request SHALL be processed independently without interference |
| PDF with Unicode / special characters | Text output SHALL be valid UTF-8, preserving the original characters |
| PDF containing only tables (no prose text) | `text[].content` will be empty strings; `tables` will contain the extracted data |
| Malformed multipart request | Return HTTP 400 with `{"error": "Invalid request format"}` |
| Request field name is not `file` | Treat the same as missing file — return HTTP 400 with `{"error": "No file provided"}` |
