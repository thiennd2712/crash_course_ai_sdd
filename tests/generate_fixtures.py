from pathlib import Path

from fpdf import FPDF
from PIL import Image


FIXTURES = Path(__file__).parent / "fixtures"


def _make_text_pdf(path: Path) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="This is page one content.")
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="This is page two content.")
    pdf.output(str(path))


def _make_zero_page_pdf(path: Path) -> None:
    pdf_bytes = (
        b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [] /Count 0 >>\nendobj\n"
        b"xref\n0 3\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n"
        b"trailer\n<< /Size 3 /Root 1 0 R >>\nstartxref\n107\n%%EOF"
    )
    path.write_bytes(pdf_bytes)


def _make_non_pdf(path: Path) -> None:
    path.write_text("This is not a PDF file.")


def _make_table_pdf(path: Path) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=10)
    with pdf.table() as table:
        row = table.row()
        row.cell("Name")
        row.cell("Age")
        row = table.row()
        row.cell("Alice")
        row.cell("30")
        row = table.row()
        row.cell("Bob")
        row.cell("25")
    pdf.output(str(path))


def _make_image_only_pdf(path: Path) -> None:
    png_path = FIXTURES / "_placeholder.png"
    img = Image.new("RGB", (1, 1), color=(255, 0, 0))
    img.save(png_path)

    pdf = FPDF()
    pdf.add_page()
    pdf.image(str(png_path), x=10, y=10, w=50)
    pdf.output(str(path))


def _make_encrypted_pdf(path: Path) -> None:
    from io import BytesIO
    from pypdf import PdfReader, PdfWriter

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="This is encrypted content.")

    reader = PdfReader(BytesIO(pdf.output()))

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.encrypt("password123")
    with open(path, "wb") as f:
        writer.write(f)


def main() -> None:
    FIXTURES.mkdir(parents=True, exist_ok=True)

    _make_text_pdf(FIXTURES / "text.pdf")
    _make_zero_page_pdf(FIXTURES / "zero_page.pdf")
    _make_non_pdf(FIXTURES / "not_a_pdf.txt")
    _make_table_pdf(FIXTURES / "table.pdf")
    _make_image_only_pdf(FIXTURES / "image_only.pdf")
    _make_encrypted_pdf(FIXTURES / "encrypted.pdf")

    print("Fixtures generated.")


if __name__ == "__main__":
    main()
