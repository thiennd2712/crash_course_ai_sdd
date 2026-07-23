import pdfplumber

from app.models import TextEntry


def extract_text(pdf: pdfplumber.PDF) -> list[TextEntry]:
    entries: list[TextEntry] = []
    for i, page in enumerate(pdf.pages):
        content = page.extract_text() or ""
        entries.append(TextEntry(page=i + 1, content=content))
    return entries
