import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.core import *

client = TestClient(app)


class DocumentTests(unittest.TestCase):
    def test_pdf(self):
        import base64, fitz

        d = fitz.open()
        p = d.new_page()
        p.insert_text((72, 72), "Invoice total: 250 USD")
        raw = d.tobytes()
        d.close()
        res = client.post(
            "/extract", json={"pdf_base64": base64.b64encode(raw).decode()}
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("250 USD", res.json()["pages"][0]["text"])

    def test_search(self):
        res = client.post(
            "/search",
            json={
                "question": "invoice",
                "pages": [{"page": 2, "text": "Invoice total"}],
            },
        )
        self.assertEqual(res.json()["evidence"][0]["page"], 2)

    def test_invalid(self):
        self.assertEqual(
            client.post("/extract", json={"pdf_base64": "bad"}).status_code, 400
        )
