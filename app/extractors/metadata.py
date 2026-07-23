import pdfplumber

from app.models import MetadataResponse


def extract_metadata(
    pdf: pdfplumber.PDF, filename: str, file_size_bytes: int
) -> MetadataResponse:
    info = pdf.metadata or {}
    return MetadataResponse(
        filename=filename,
        page_count=len(pdf.pages),
        file_size_bytes=file_size_bytes,
        title=info.get("Title"),
        author=info.get("Author"),
        subject=info.get("Subject"),
        creator=info.get("Creator"),
        producer=info.get("Producer"),
        creation_date=_format_date(info.get("CreationDate")),
        modification_date=_format_date(info.get("ModDate")),
    )


def _format_date(date_val: object) -> str | None:
    if date_val is None:
        return None
    return str(date_val)
