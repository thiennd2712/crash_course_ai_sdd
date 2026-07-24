def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


class TestConvertValid:
    def test_text_pdf_returns_200_with_valid_schema(self, client, text_pdf):
        with open(text_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.pdf", f, "application/pdf")})
        assert resp.status_code == 200
        body = resp.json()
        assert "metadata" in body
        assert "content" in body
        assert "tables" in body
        assert body["metadata"]["page_count"] == 2
        assert body["metadata"]["filename"] == "test.pdf"
        assert len(body["content"]) == 2
        assert body["content"][0]["page"] == 1
        assert body["content"][1]["page"] == 2
        assert "page one" in body["content"][0]["text"].lower()
        assert "page two" in body["content"][1]["text"].lower()

    def test_zero_page_pdf(self, client, zero_page_pdf):
        with open(zero_page_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("empty.pdf", f, "application/pdf")})
        assert resp.status_code == 200
        body = resp.json()
        assert body["metadata"]["page_count"] == 0
        assert body["content"] == []
        assert body["tables"] == []

    def test_table_pdf_returns_tables(self, client, table_pdf):
        with open(table_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("table.pdf", f, "application/pdf")})
        assert resp.status_code == 200
        body = resp.json()
        assert len(body["tables"]) >= 1
        table = body["tables"][0]
        assert table["page"] == 1
        assert table["table_index"] == 0
        assert len(table["rows"]) >= 2
        assert table["rows"][0] == ["Name", "Age"]
        assert ["Alice", "30"] in table["rows"]

    def test_image_only_pdf_returns_empty_text(self, client, image_only_pdf):
        with open(image_only_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("img.pdf", f, "application/pdf")})
        assert resp.status_code == 200
        body = resp.json()
        assert body["metadata"]["page_count"] == 1
        assert len(body["content"]) == 1
        assert body["content"][0]["text"] == "" or body["content"][0]["text"] is None

    def test_encrypted_pdf_returns_400(self, client, encrypted_pdf):
        with open(encrypted_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("enc.pdf", f, "application/pdf")})
        assert resp.status_code == 400
        assert "encrypted" in resp.json()["error"].lower()


class TestDecryption:
    def test_encrypted_pdf_with_correct_password_returns_200(self, client, encrypted_pdf):
        with open(encrypted_pdf, "rb") as f:
            resp = client.post(
                "/convert",
                files={"file": ("enc.pdf", f, "application/pdf")},
                data={"password": "password123"},
            )
        assert resp.status_code == 200
        body = resp.json()
        assert "metadata" in body
        assert "text" in body
        assert "tables" in body
        assert body["metadata"]["page_count"] == 1
        assert "encrypted content" in body["text"][0]["content"].lower()

    def test_encrypted_pdf_with_wrong_password_returns_401(self, client, encrypted_pdf):
        with open(encrypted_pdf, "rb") as f:
            resp = client.post(
                "/convert",
                files={"file": ("enc.pdf", f, "application/pdf")},
                data={"password": "wrongpassword"},
            )
        assert resp.status_code == 401
        assert resp.json()["error"] == "Incorrect password"

    def test_encrypted_pdf_without_password_returns_400(self, client, encrypted_pdf):
        with open(encrypted_pdf, "rb") as f:
            resp = client.post(
                "/convert", files={"file": ("enc.pdf", f, "application/pdf")}
            )
        assert resp.status_code == 400
        assert (
            resp.json()["error"]
            == "PDF is encrypted. Please provide a password."
        )

    def test_encrypted_pdf_with_empty_password_returns_400(self, client, encrypted_pdf):
        with open(encrypted_pdf, "rb") as f:
            resp = client.post(
                "/convert",
                files={"file": ("enc.pdf", f, "application/pdf")},
                data={"password": ""},
            )
        assert resp.status_code == 400
        assert (
            resp.json()["error"]
            == "PDF is encrypted. Please provide a password."
        )

    def test_unencrypted_pdf_with_password_returns_200(self, client, text_pdf):
        with open(text_pdf, "rb") as f:
            resp = client.post(
                "/convert",
                files={"file": ("test.pdf", f, "application/pdf")},
                data={"password": "somepassword"},
            )
        assert resp.status_code == 200
        assert resp.json()["metadata"]["page_count"] == 2


class TestConvertInvalid:
    def test_no_file_returns_400(self, client):
        resp = client.post("/convert")
        assert resp.status_code == 400
        assert resp.json()["error"] == "No file provided"

    def test_non_pdf_returns_400(self, client, non_pdf):
        with open(non_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.txt", f, "text/plain")})
        assert resp.status_code == 400
        assert resp.json()["error"] == "File is not a valid PDF"

    def test_non_pdf_with_pdf_mime_but_wrong_bytes(self, client, non_pdf):
        with open(non_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.pdf", f, "application/pdf")})
        assert resp.status_code == 400
        assert resp.json()["error"] == "File is not a valid PDF"

    def test_oversized_file_returns_413(self, client, monkeypatch):
        import os
        monkeypatch.setenv("MAX_FILE_SIZE_BYTES", "10")
        resp = client.post("/convert", files={"file": ("big.pdf", b"x" * 20, "application/pdf")})
        assert resp.status_code == 413
        assert resp.json()["error"] == "File too large"

    def test_missing_file_field_returns_400(self, client):
        resp = client.post("/convert", data={"foo": "bar"})
        assert resp.status_code == 400


class TestResponseSchema:
    def test_content_type_is_json(self, client, text_pdf):
        with open(text_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.pdf", f, "application/pdf")})
        assert resp.headers["content-type"] == "application/json"

    def test_metadata_fields(self, client, text_pdf):
        with open(text_pdf, "rb") as f:
            resp = client.post("/convert", files={"file": ("test.pdf", f, "application/pdf")})
        body = resp.json()
        meta = body["metadata"]
        assert isinstance(meta["filename"], str)
        assert isinstance(meta["page_count"], int)
        assert isinstance(meta["file_size_bytes"], int)
        # Optional fields should be None or string
        for field in ["title", "author", "subject", "creator", "producer", "creation_date", "modification_date"]:
            assert meta[field] is None or isinstance(meta[field], str)
