from typing import Literal, Optional
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel
from ingest import read_pdf
import time
from google.genai import errors
from datetime import date
from pydantic import Field
import httpx
from google.genai import types

# MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]
MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]

# def generate(contents, config):
#     for model in MODELS:
#         for wait in (2, 5):
#             try:
#                 return client.models.generate_content(
#                     model=model, contents=contents, config=config)
#             except errors.ServerError:
#                 print(f"{model} is busy, waiting {wait}s...")
#                 time.sleep(wait)
#     raise RuntimeError("All models are busy. Try again in a few minutes.")

def generate(contents, config):
    for model in MODELS:
        for wait in (2, 5):
            try:
                print(f"Calling {model}...", flush=True)
                return client.models.generate_content(
                    model=model, contents=contents, config=config)
            except (errors.APIError, httpx.TransportError) as e:
                print(f"{model} failed: {e}. Waiting {wait}s...", flush=True)
                time.sleep(wait)
    raise RuntimeError("Gemini is unavailable. Try again in a few minutes.")

load_dotenv()
# client = genai.Client()
client = genai.Client(http_options=types.HttpOptions(timeout=60_000))  # 60 seconds

class Obligation(BaseModel):
    party: Optional[str]
    action: str
    # due_date: Optional[str]        # YYYY-MM-DD, only if written in the text
    due_date: Optional[str] = Field(description="YYYY-MM-DD, only if a calendar date is written")
    deadline_text: Optional[str]   # e.g. "within 30 days"
    date_type: Literal["explicit", "relative", "none"]
    quote: str

PROMPT = """List the obligations in this contract page.
Copy each quote word for word. Never invent a party or date.
Fill due_date only when a calendar date is written.
Include notice periods for termination or renewal, even if worded with "may".
Do not list permissions ("may"), except termination or renewal notices.
PAGE:
"""

def clean(s):
    return " ".join(s.split()).lower()

def valid_date(s):
    try:
        return date.fromisoformat(s).isoformat()
    except (TypeError, ValueError):
        return None

def extract(path):
    results = []
    for p in read_pdf(path):
        response = generate(
            PROMPT + p["text"],
            {"response_mime_type": "application/json",
             "response_schema": list[Obligation]},
        )
        for o in response.parsed or []:
            item = o.model_dump()
            item["due_date"] = valid_date(item["due_date"])
            item["page"] = p["page"]
            item["verified"] = bool(clean(o.quote)) and clean(o.quote) in clean(p["text"])
            results.append(item)
    return results

if __name__ == "__main__":
    for item in extract("contract.pdf"):
        print(item, "\n")

