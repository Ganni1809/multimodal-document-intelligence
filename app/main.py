from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from .core import extract, search
from .security import configure_security

app = FastAPI(title="Document Intelligence", version="0.2.0")

configure_security(app, body_limit=7200000)


@app.get("/health")
def health():
    return {"status": "ok"}


class PDFInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pdf_base64: str = Field(max_length=7000000)
    ocr: bool = False


class Page(BaseModel):
    model_config = ConfigDict(extra="forbid")
    page: int = Field(ge=1)
    text: str = Field(max_length=100000)
    tables: list[list[list[str | None]]] = Field(default_factory=list, max_length=100)


class Query(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=1000)
    pages: list[Page] = Field(max_length=30)


@app.post("/extract")
def parse(req: PDFInput):
    try:
        return extract(req.pdf_base64, req.ocr)
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@app.post("/search")
def lookup(req: Query):
    return {"evidence": search(req.question, [p.model_dump() for p in req.pages])}
