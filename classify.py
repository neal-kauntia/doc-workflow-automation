from contextlib import closing
from typing import Literal, Optional
from pydantic import BaseModel
from db import connect
from extract import generate
from ingest import read_pdf

class DocInfo(BaseModel):
    document_type: Literal["service agreement", "statement of work", "other"]
    parties: list[str]
    effective_date: Optional[str]

def open_db():
    con = connect()
    con.execute("""CREATE TABLE IF NOT EXISTS documents (
        name TEXT PRIMARY KEY, type TEXT, parties TEXT, effective_date TEXT)""")
    return con

def classify_and_save(path, name):
    text = "\n".join(p["text"] for p in read_pdf(path))
    info = generate(
        "Classify this document. Use null if no effective date is written.\n\n" + text,
        {"response_mime_type": "application/json", "response_schema": DocInfo},
    ).parsed
    with closing(open_db()) as con, con:
        con.execute("INSERT OR REPLACE INTO documents VALUES (?, ?, ?, ?)",
                    (name, info.document_type, ", ".join(info.parties), info.effective_date))

def list_documents():
    with closing(open_db()) as con:
        return [dict(r) for r in con.execute("SELECT * FROM documents")]

if __name__ == "__main__":
    classify_and_save("contract.pdf", "contract.pdf")
    print(list_documents())