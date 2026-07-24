"""
Manual test: send a PDF to the /convert endpoint.
Edit the CONFIG block below to change PDF, URL, timeout, or password.
"""

import json
import sys
from pathlib import Path

import httpx

# ============================================================
# CONFIG – edit these values for different runs
# ============================================================

BASE_URL = "http://localhost:8000"
TIMEOUT_SECONDS = 300
PASSWORD = None  # set to a string for encrypted PDFs, e.g. "mypass"
PDF_PATH = (
    Path(__file__).parent
    / "Vibe Coding - Hands-on Experience in Projects - Khoa Tran & Sang Nguyen.pdf"
)
# PDF_PATH = Path(__file__).parent / "encrypted.pdf"

# ============================================================
# Script
# ============================================================


def send_pdf() -> dict:
    if not PDF_PATH.exists():
        print(f"ERROR: File not found: {PDF_PATH}", file=sys.stderr)
        sys.exit(1)

    file_bytes = PDF_PATH.read_bytes()

    print(f"File    : {PDF_PATH.name}")
    print(f"Size    : {len(file_bytes) / 1024 / 1024:.1f} MB")
    print(f"URL     : {BASE_URL}/convert")
    print(f"Timeout : {TIMEOUT_SECONDS}s")
    if PASSWORD:
        print(f"Password: (set)")
    print("-" * 50)

    files = {"file": (PDF_PATH.name, file_bytes, "application/pdf")}
    data = {}
    if PASSWORD:
        data["password"] = PASSWORD

    try:
        response = httpx.post(
            f"{BASE_URL}/convert",
            files=files,
            data=data,
            timeout=TIMEOUT_SECONDS,
        )
    except httpx.ReadTimeout:
        print(
            f"ERROR: Server did not respond within {TIMEOUT_SECONDS}s (timeout)",
            file=sys.stderr,
        )
        sys.exit(1)
    except httpx.ConnectError:
        print(
            f"ERROR: Cannot connect to {BASE_URL} — is the server running?",
            file=sys.stderr,
        )
        sys.exit(1)

    if response.status_code != 200:
        print(f"ERROR: HTTP {response.status_code}", file=sys.stderr)
        try:
            print(
                json.dumps(response.json(), indent=2, ensure_ascii=False),
                file=sys.stderr,
            )
        except Exception:
            print(response.text, file=sys.stderr)
        sys.exit(1)

    body = response.json()
    status = body.get("status", "unknown")
    elapsed_ms = body.get("metadata", {}).get("processing_time_ms", 0)
    partial = body.get("metadata", {}).get("partial_reason")

    print(f"Status  : {status} | Time: {elapsed_ms / 1000:.1f}s")
    if partial:
        print(f"Partial : {partial}")

    result = {"status_code": response.status_code, **body}
    output_path = PDF_PATH.with_suffix(".json")
    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Saved   : {output_path}")

    return result


if __name__ == "__main__":
    send_pdf()
