from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def client():
    app = create_app()
    with TestClient(app) as c:
        yield c


@pytest.fixture
def text_pdf():
    return FIXTURES / "text.pdf"


@pytest.fixture
def zero_page_pdf():
    return FIXTURES / "zero_page.pdf"


@pytest.fixture
def table_pdf():
    return FIXTURES / "table.pdf"


@pytest.fixture
def image_only_pdf():
    return FIXTURES / "image_only.pdf"


@pytest.fixture
def encrypted_pdf():
    return FIXTURES / "encrypted.pdf"


@pytest.fixture
def non_pdf():
    return FIXTURES / "not_a_pdf.txt"
