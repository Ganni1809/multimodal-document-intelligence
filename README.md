# Multimodal Document Intelligence

Local PDF text and layout-aware table extraction, optional OCR for scanned pages, provenance-preserving results, and evidence search.

> Local reference implementation using synthetic data and deterministic components. Production deployment requires additional controls and validation.

## Architecture

```mermaid
flowchart TD
 D[PDF bytes] --> V[Validate size and pages]
 V --> P[PyMuPDF page parser]
 P --> T[Text and tables]
 P --> O[Optional Tesseract OCR]
 T --> J[Page provenance]
 O --> J
 J --> S[Evidence search]
```

See [architecture notes](docs/architecture.md) for design choices, limitations and extension points.

## Quick start

Requires Python 3.11 or 3.12.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/docs for interactive API documentation. All sample inputs are synthetic.

### Example

POST `/search` with this JSON using Swagger UI:

```json
{
  "question": "invoice total",
  "pages": [
    {
      "page": 1,
      "text": "Invoice total: 250.00 USD",
      "tables": []
    }
  ]
}
```

### Docker

```bash
docker compose up --build
```

Open http://127.0.0.1:8000/docs. Stop with `docker compose down`.

## Engineering notes

- PDF endpoint accepts base64-encoded PDFs, extracts page text and tables using PyMuPDF, and preserves page numbers.
- Optional OCR uses PyMuPDF's Tesseract interface when installed locally; unavailable OCR is reported explicitly. The default Docker image does not install Tesseract.
- Text search is deterministic lexical evidence retrieval, not generative multimodal QA. Vision LLMs, vector retrieval and document schemas are extension points.
- Limits: 5 MB decoded input and 30 pages. Do not process untrusted documents outside a sandbox in production. Table extraction is layout-dependent.

## Repository layout

- `app/`: application and service logic
- `data/`: synthetic fixtures
- `tests/`: unit and API tests
- `docs/`: architecture and limitations
- `.github/workflows/ci.yml`: test workflow
- `Dockerfile`, `compose.yaml`: reproducible container entry point

No API keys are required for the default mode. Do not commit real secrets, private documents or production telemetry.


## Security and deployment

See [SECURITY.md](SECURITY.md) before running outside localhost. Request size, schema validation and response headers are enforced by the application. Set `PORTFOLIO_API_TOKEN` for authenticated API access (send `Authorization: Bearer <token>`), and `PORTFOLIO_ANALYST_TOKEN` for privileged actions (send via `X-Portfolio-Analyst-Token`). Use distinct random values of at least 32 characters. Do not expose the local demo to untrusted networks. Docker Compose uses reduced privileges and resource limits.
