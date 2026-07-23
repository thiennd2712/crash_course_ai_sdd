import pdfplumber

from app.models import TableEntry


def extract_tables(pdf: pdfplumber.PDF) -> list[TableEntry]:
    entries: list[TableEntry] = []
    for i, page in enumerate(pdf.pages):
        tables = page.extract_tables()
        for j, table in enumerate(tables):
            rows: list[list[str]] = []
            for row in table:
                rows.append([cell or "" for cell in row])
            entries.append(TableEntry(page=i + 1, table_index=j, rows=rows))
    return entries
