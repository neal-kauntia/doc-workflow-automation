from typing import Literal, Optional
from pydantic import BaseModel
from extract import generate
from ingest import read_pdf


class DocInfo(BaseModel):
    document_type: Literal["service agreement", "statement of work", "other"]
    parties: list[str]
    effective_date: Optional[str]


def classify(path):
    text = "\n".join(p["text"] for p in read_pdf(path))
    info = generate(
        "Classify this document. Use null if no effective date is written.\n\n" + text,
        {"response_mime_type": "application/json", "response_schema": DocInfo},
    ).parsed
    if info is None:
        return {"type": "other", "parties": "", "effective_date": None}
    return {"type": info.document_type, "parties": ", ".join(info.parties),
            "effective_date": info.effective_date}
