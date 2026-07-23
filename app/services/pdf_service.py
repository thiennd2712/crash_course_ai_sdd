import io
import logging

import pdfplumber
from fastapi import HTTPException, UploadFile
from pdfplumber.utils.exceptions import PdfminerException

from app.extractors.metadata import extract_metadata
from app.extractors.tables import extract_tables
from app.extractors.text import extract_text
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
        text = extract_text(pdf)
        tables = extract_tables(pdf)

    return ConvertResponse(metadata=metadata, text=text, tables=tables)
