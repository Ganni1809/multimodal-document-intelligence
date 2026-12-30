# Architecture: Multimodal Document Intelligence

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

- PDF endpoint accepts base64-encoded PDFs, extracts page text and tables using PyMuPDF, and preserves page numbers.
- Optional OCR uses PyMuPDF's Tesseract interface when installed locally; unavailable OCR is reported explicitly. The default Docker image does not install Tesseract.
- Text search is deterministic lexical evidence retrieval, not generative multimodal QA. Vision LLMs, vector retrieval and document schemas are extension points.
- Limits: 5 MB decoded input and 30 pages. Do not process untrusted documents outside a sandbox in production. Table extraction is layout-dependent.

## Trust and deployment boundary

The sample system is a local reference implementation, not a hardened multi-tenant service. Bind to localhost; before exposing it, add authentication, rate limits, persistent storage as appropriate, monitoring and review of privacy/security requirements. Never use real customer data in the included fixtures. Test with representative data before making performance claims.

## Verification

Run `python -m unittest discover -s tests -v`. Tests exercise deterministic behavior on synthetic inputs; no model-quality or production-throughput claim is implied.
