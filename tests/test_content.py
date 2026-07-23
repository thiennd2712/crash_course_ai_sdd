import pytest

from app.extractors.contacts import extract_contacts
from app.extractors.emails import extract_emails
from app.extractors.keywords import extract_keywords
from app.extractors.links import extract_links
from app.extractors.text import extract_content
import pdfplumber


class TestContentExtractor:
    def test_content_entry_has_page_text_title(self, client, text_pdf):
        with open(text_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.pdf", f, "application/pdf")})
        body = resp.json()
        entry = body["content"][0]
        assert "page" in entry
        assert "text" in entry
        assert "title" in entry

    def test_title_detected_on_large_font_page(self, client, title_doc_pdf):
        with open(title_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("title.pdf", f, "application/pdf")})
        body = resp.json()
        page1 = body["content"][0]
        assert page1["title"] is not None
        assert "annual" in page1["title"].lower() or "report" in page1["title"].lower()

    def test_title_fallback_to_first_line(self, client, title_doc_pdf):
        with open(title_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("title.pdf", f, "application/pdf")})
        body = resp.json()
        page2 = body["content"][1]
        assert page2["title"] is not None

    def test_title_none_for_empty_page(self, client, zero_page_pdf):
        with open(zero_page_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("empty.pdf", f, "application/pdf")})
        body = resp.json()
        assert body["content"] == []


class TestContactExtractor:
    def test_extracts_phone_numbers(self, client, contact_doc_pdf):
        with open(contact_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("contact.pdf", f, "application/pdf")})
        body = resp.json()
        assert len(body["contacts"]) >= 1

    def test_deduplicates_contacts(self, client, contact_doc_pdf):
        with open(contact_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("contact.pdf", f, "application/pdf")})
        body = resp.json()
        contacts = body["contacts"]
        assert len(contacts) == len(set(contacts))

    def test_empty_contacts_for_text_pdf(self, client, text_pdf):
        with open(text_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.pdf", f, "application/pdf")})
        body = resp.json()
        assert body["contacts"] == []


class TestLinkExtractor:
    def test_extracts_links(self, client, link_doc_pdf):
        with open(link_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("link.pdf", f, "application/pdf")})
        body = resp.json()
        assert len(body["links"]) >= 1

    def test_deduplicates_links(self, client, link_doc_pdf):
        with open(link_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("link.pdf", f, "application/pdf")})
        body = resp.json()
        links = body["links"]
        assert len(links) == len(set(links))

    def test_empty_links_for_text_pdf(self, client, text_pdf):
        with open(text_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.pdf", f, "application/pdf")})
        body = resp.json()
        assert body["links"] == []


class TestKeywordExtractor:
    def test_extracts_keywords(self, client, keyword_doc_pdf):
        with open(keyword_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("keyword.pdf", f, "application/pdf")})
        body = resp.json()
        assert len(body["keywords"]) >= 1

    def test_keywords_sorted_by_count(self, client, keyword_doc_pdf):
        with open(keyword_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("keyword.pdf", f, "application/pdf")})
        body = resp.json()
        counts = [k["count"] for k in body["keywords"]]
        assert counts == sorted(counts, reverse=True)

    def test_keywords_exclude_stop_words(self, client, keyword_doc_pdf):
        with open(keyword_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("keyword.pdf", f, "application/pdf")})
        body = resp.json()
        words = [k["word"] for k in body["keywords"]]
        assert "the" not in words
        assert "and" not in words
        assert "is" not in words

    def test_keywords_max_10(self, client, keyword_doc_pdf):
        with open(keyword_doc_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("keyword.pdf", f, "application/pdf")})
        body = resp.json()
        assert len(body["keywords"]) <= 10

    def test_empty_keywords_for_image_only(self, client, image_only_pdf):
        with open(image_only_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("img.pdf", f, "application/pdf")})
        body = resp.json()
        assert body["keywords"] == []


class TestEmailExtractor:
    def test_extracts_emails(self, client, international_contact_pdf):
        with open(international_contact_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("intl.pdf", f, "application/pdf")})
        body = resp.json()
        assert "contact@example.com" in body["emails"]

    def test_empty_emails_for_text_pdf(self, client, text_pdf):
        with open(text_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.pdf", f, "application/pdf")})
        body = resp.json()
        assert body["emails"] == []


class TestUnitExtractors:
    def test_extract_contacts(self):
        text = "Call (555) 123-4567 or +1-800-555-0199. Repeat: (555) 123-4567"
        result = extract_contacts(text)
        assert len(result) == 2
        assert "(555) 123-4567" in result
        assert "+1-800-555-0199" in result

    def test_extract_contacts_empty(self):
        assert extract_contacts("") == []

    def test_extract_international_contacts(self):
        text = "Vietnam: +99 88 7777 6666 North America: +1 844 555 0199\n+99 88 7777 6655 Europe: +99 7 44 77 49 24\nAustralia: +99 411 555 342 Japan: +99 55 444 333 222 111"
        result = extract_contacts(text)
        assert len(result) == 6
        assert "+99 88 7777 6666" in result
        assert "+1 844 555 0199" in result
        assert "+99 88 7777 6655" in result
        assert "+99 7 44 77 49 24" in result
        assert "+99 411 555 342" in result
        assert "+99 55 444 333 222 111" in result

    def test_extract_contacts_rejects_bare_numbers(self):
        assert extract_contacts("10") == []
        assert extract_contacts("555") == []
        assert extract_contacts("page 12") == []
        assert extract_contacts("123") == []

    def test_extract_contacts_rejects_newline_separated(self):
        assert extract_contacts("(1)\n1") == []
        assert extract_contacts("1\n2\n3") == []

    def test_extract_emails(self):
        text = "Contact us at user@domain.tld or admin@example.co.uk for info."
        result = extract_emails(text)
        assert len(result) == 2
        assert "user@domain.tld" in result
        assert "admin@example.co.uk" in result

    def test_extract_emails_empty(self):
        assert extract_emails("") == []

    def test_extract_keywords(self):
        text = "the fox the fox the dog dog dog cat"
        result = extract_keywords(text)
        assert len(result) <= 10
        assert result[0].word in ("fox", "dog")

    def test_extract_keywords_empty(self):
        assert extract_keywords("") == []

    def test_extract_keywords_stop_words(self):
        text = "the the the the a a a an an in of and to is it"
        result = extract_keywords(text)
        assert result == []


class TestIntegrationExample:
    def test_example_input_output(self):
        text = (
            "Vietnam: +99 88 7777 6666 North America: +1 844 555 0199\n"
            "+99 88 7777 6655 Europe: +99 7 44 77 49 24\n"
            "Australia: +99 411 555 342 Japan: +99 55 444 333 222 111\n"
            "Email: contact@example.com Website: www.example.com"
        )
        contacts = extract_contacts(text)
        emails = extract_emails(text)

        expected_contacts = [
            "+99 88 7777 6666", "+1 844 555 0199", "+99 88 7777 6655",
            "+99 7 44 77 49 24", "+99 411 555 342", "+99 55 444 333 222 111"
        ]
        expected_emails = ["contact@example.com"]

        assert contacts == expected_contacts
        assert emails == expected_emails
