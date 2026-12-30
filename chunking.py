"""Split pages at clause boundaries and keep the nearest heading with each chunk."""
import re

CLAUSE = re.compile(r"^\s*(\d+(\.\d+)*[.)]?\s|\([a-z0-9]+\)\s|[•\-]\s)")
NUMBERED_HEADING = re.compile(r"^\s*(section|article|schedule|exhibit|annex)\b", re.I)
LIMIT = 900


def is_heading(line):
    text = line.strip()
    if not text or len(text) > 70 or text.endswith((".", ";", ",", ":")):
        return False
    words = re.sub(r"^\d+(\.\d+)*[.)]?\s*", "", text)
    return bool(NUMBERED_HEADING.match(text) or (words and words.isupper())
                or (CLAUSE.match(text) and words.istitle()))


def chunk_page(text, heading=""):
    """Return (chunks, last heading seen) so a heading carries to the next page."""
    chunks, current = [], []

    def flush():
        body = " ".join(current).strip()
        current.clear()
        while body:
            cut = len(body) if len(body) <= LIMIT else (body.rfind(". ", 0, LIMIT) + 1 or LIMIT)
            piece, body = body[:cut].strip(), body[cut:].strip()
            chunks.append(f"{heading}: {piece}" if heading else piece)

    for line in text.splitlines():
        if not line.strip():
            continue
        if is_heading(line):
            flush()
            heading = line.strip()
            continue
        if CLAUSE.match(line):
            flush()
        current.append(line.strip())
    flush()
    return chunks, heading
