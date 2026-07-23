# Product

A REST API service for converting PDF documents to structured JSON.

## Who it's for

Developers and systems that need to programmatically extract and process content
from PDF files — text, document metadata, and tables — via a single HTTP
endpoint.

## Core capability

`POST /convert` — upload a PDF (up to 1 MB, configurable), receive a JSON
response with:

- **Metadata**: filename, page count, file size, PDF info-dictionary fields
  (title, author, subject, etc.; `null` when absent).
- **Text**: extracted text per page (1-indexed, empty string for image-only
  pages).
- **Tables**: rows × cells arrays, with page number and per-page table index;
  empty list when none present.

## Out of scope (current iteration)

- Image extraction, processing, or return.
- Encrypted / password-protected PDFs (rejected with 400).
- Multi-file / batch uploads.
