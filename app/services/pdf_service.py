import io
import logging

import pdfplumber
from fastapi import HTTPException, UploadFile
from pdfplumber.utils.exceptions import PdfminerException

from app.extractors.contacts import extract_contacts
from app.extractors.emails import extract_emails
from app.extractors.keywords import extract_keywords
from app.extractors.links import extract_links
from app.extractors.metadata import extract_metadata
from app.extractors.tables import extract_tables
from app.extractors.text import extract_content
from app.models import ConvertResponse

logger = logging.getLogger(__name__)


def _is_encrypted(exc: PdfminerException) -> bool:
    ctx = exc.__context__
    if ctx is not None and "password" in type(ctx).__name__.lower():
        return True
    return False


def convert_pdf(file: UploadFile, password: str | None = None) -> ConvertResponse:
    raw = file.file.read()
    file_size = len(raw)
    password = password.strip() if password else ""

    try:
        pdf = pdfplumber.open(io.BytesIO(raw))
    except PdfminerException as exc:
        if not _is_encrypted(exc):
            raise HTTPException(status_code=400, detail="Failed to read PDF") from exc

        if not password:
            raise HTTPException(
                status_code=400,
                detail="PDF is encrypted. Please provide a password.",
            )

        try:
            pdf = pdfplumber.open(io.BytesIO(raw), password=password)
        except Exception:
            raise HTTPException(status_code=401, detail="Incorrect password")
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Failed to read PDF") from exc

    with pdf:
        metadata = extract_metadata(pdf, file.filename or "unknown", file_size)
        content = extract_content(pdf)
        tables = extract_tables(pdf)

        full_text = "\n".join(entry.text for entry in content)
        contacts = extract_contacts(full_text)
        links = extract_links(pdf)
        keywords = extract_keywords(full_text)
        emails = extract_emails(full_text)

    return ConvertResponse(
        metadata=metadata,
        content=content,
        tables=tables,
        contacts=contacts,
        links=links,
        keywords=keywords,
        emails=emails,
    )
