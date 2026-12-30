import os
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class BoundaryTests(unittest.TestCase):
    def test_security_headers(self):
        response = client.get("/health")
        self.assertEqual(response.headers["x-content-type-options"], "nosniff")
        self.assertEqual(response.headers["cache-control"], "no-store")

    def test_invalid_host(self):
        self.assertEqual(
            client.get("/health", headers={"Host": "untrusted.example"}).status_code,
            400,
        )

    def test_wrong_media_type(self):
        self.assertEqual(client.post("/invalid", content="x").status_code, 415)

    def test_body_limit(self):
        response = client.post(
            "/invalid",
            content=b"x" * 7_300_000,
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(response.status_code, 413)

    def test_stream_limit(self):
        def chunks():
            for _ in range(8):
                yield b"x" * 1_000_000

        response = client.post(
            "/invalid", content=chunks(), headers={"Content-Type": "application/json"}
        )
        self.assertEqual(response.status_code, 413)

    def test_excessive_content_length(self):
        response = client.post(
            "/invalid",
            content=b"x",
            headers={"Content-Type": "application/json", "Content-Length": "9" * 5000},
        )
        self.assertEqual(response.status_code, 413)

    def test_weak_configured_token_fails_closed(self):
        with patch.dict(os.environ, {"PORTFOLIO_API_TOKEN": "weak"}):
            self.assertEqual(
                client.get(
                    "/docs", headers={"Authorization": "Bearer weak"}
                ).status_code,
                401,
            )

    def test_token_gate(self):
        token = "a" * 32
        with patch.dict(os.environ, {"PORTFOLIO_API_TOKEN": token}):
            self.assertEqual(client.get("/docs").status_code, 401)
            self.assertEqual(
                client.get(
                    "/docs", headers={"Authorization": "Bearer " + token}
                ).status_code,
                200,
            )
            self.assertEqual(client.get("/health").status_code, 200)

    def test_large_page_rejected(self):
        import base64
        import fitz

        with fitz.open() as doc:
            doc.new_page(width=5000, height=5000)
            payload = base64.b64encode(doc.tobytes()).decode()
        self.assertEqual(
            client.post("/extract", json={"pdf_base64": payload}).status_code, 400
        )
