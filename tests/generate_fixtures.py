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


def _make_contact_pdf(path: Path) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="Contact us at (555) 123-4567 or +1-800-555-0199.")
    pdf.ln(10)
    pdf.cell(text="Office: 555.123.4567 ext 123")
    pdf.ln(10)
    pdf.cell(text="No phone here: 12345 is too short.")
    pdf.ln(10)
    pdf.cell(text="Repeat: (555) 123-4567 should appear once.")
    pdf.output(str(path))


def _make_link_pdf(path: Path) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="Visit https://example.com for details.")
    pdf.ln(10)
    pdf.cell(text="Also see www.test.org and http://foo.bar/baz")
    pdf.ln(10)
    pdf.cell(text="Email: mailto:user@example.com")
    pdf.ln(10)
    pdf.cell(text="FTP: ftp://files.example.com/data")
    pdf.ln(10)
    pdf.cell(text="No link here: just plain text.")
    pdf.output(str(path))


def _make_keyword_pdf(path: Path) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    text = (
        "the quick brown fox jumps over the lazy dog "
        "the fox is quick and the dog is lazy "
        "quick fox lazy dog the the the "
    )
    pdf.cell(text=text)
    pdf.output(str(path))


def _make_title_pdf(path: Path) -> None:
    pdf = FPDF()

    pdf.add_page()
    pdf.set_font("Helvetica", size=20)
    pdf.cell(text="Annual Report")
    pdf.ln(15)
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="This is the body content of the report.")

    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="Page two has uniform font size throughout.")
    pdf.ln(10)
    pdf.cell(text="No larger text here at all.")

    pdf.output(str(path))


def _make_international_contact_pdf(path: Path) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="Vietnam: +99 88 7777 6666 North America: +1 844 555 0199")
    pdf.ln(10)
    pdf.cell(text="+99 88 7777 6655 Europe: +99 7 44 77 49 24")
    pdf.ln(10)
    pdf.cell(text="Australia: +99 411 555 342 Japan: +99 55 444 333 222 111")
    pdf.ln(10)
    pdf.cell(text="Email: contact@example.com Website: www.example.com")
    pdf.output(str(path))


def main() -> None:
    FIXTURES.mkdir(parents=True, exist_ok=True)

    _make_text_pdf(FIXTURES / "text.pdf")
    _make_zero_page_pdf(FIXTURES / "zero_page.pdf")
    _make_non_pdf(FIXTURES / "not_a_pdf.txt")
    _make_table_pdf(FIXTURES / "table.pdf")
    _make_image_only_pdf(FIXTURES / "image_only.pdf")
    _make_encrypted_pdf(FIXTURES / "encrypted.pdf")
    _make_contact_pdf(FIXTURES / "contact_doc.pdf")
    _make_link_pdf(FIXTURES / "link_doc.pdf")
    _make_keyword_pdf(FIXTURES / "keyword_doc.pdf")
    _make_title_pdf(FIXTURES / "title_doc.pdf")
    _make_international_contact_pdf(FIXTURES / "international_contact.pdf")

    print("Fixtures generated.")


if __name__ == "__main__":
    main()
