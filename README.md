# Contract Obligation Review

A local MVP for IGPT Applied AI Club Hackathon, Problem Statement 8. It reads a service agreement, suggests obligations with the exact source quote and page, and turns human-approved items into tracked tasks.

**This tool supports document review and workflow management. It is not legal advice.**

## Features

- PDF and DOCX upload with page-by-page text extraction (DOCX is converted to PDF)
- Obligation extraction into a fixed schema, with a check that each quote appears on its page
- Document type, parties and effective date
- Approve, edit or reject each suggestion before it becomes a task
- Dashboard with overdue, due soon, upcoming, needs date and completed tasks, plus CSV export
- Questions and answers over the documents, with cited passages
- Password login with two roles: reviewer (full access) and viewer (dashboard and questions)

## Architecture

```mermaid
flowchart TD
    U[User] --> L[Login: reviewer or viewer]
    L --> UI[Streamlit app]
    UI -->|upload PDF| F[(uploads folder)]
    F --> T[PyMuPDF: text per page]
    T --> X[Gemini: obligations and document type]
    X --> V[Quote and date checks]
    V --> DB[(SQLite: app.db)]
    DB --> R[Human review]
    R -->|approve or reject| DB
    DB --> D[Dashboard and CSV export]
    T --> C[600-character chunks]
    C --> E[Gemini embeddings]
    E --> VS[(Chroma index)]
    UI -->|question| Q[Retrieve top 4 chunks]
    VS --> Q
    Q --> A[Gemini answer with citations]
```

| Purpose | Model |
|---|---|
| Extraction, classification, answers | `gemini-3.8-flash` and `gemini-3.5-flash-lite` (one is the fallback) |
| Embeddings | `gemini-embedding-2` |

## Setup (Windows)

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Create a file named `.env`:

```
GEMINI_API_KEY=your_key
REVIEWER_PASSWORD=choose_one
VIEWER_PASSWORD=choose_another
```

Run:

```
python -m streamlit run app.py
```

## Demo data

`make_sample.py` and `make_sample2.py` create fictional agreements (`contract.pdf`, `contract2.pdf`). Upload them from the app.

## Evaluation

See [EVALUATION.md](EVALUATION.md). To rerun the extraction test, create the two samples, then run `python evaluate.py`.

## Known limitations

- Scanned (image) PDFs are not supported. DOCX conversion needs Microsoft Word on Windows, and page numbers refer to the converted PDF.
- Extraction works one page at a time, so a clause split across pages may be missed or cut.
- The model can miss obligations or list permissions as obligations. Every suggestion needs review.
- The quote check confirms the text exists, not that it was interpreted correctly.
- Reminders show only inside the app. No emails are sent.
- Recurring tasks do not create their next occurrence.
- Login uses one shared password per role. There are no user accounts or workspaces.
- Files and databases are not encrypted, and there are no retention controls.
- Documents are identified by file name.
- Document text is sent to Google. The free tier may use it to improve Google's products, so use only fictional or public documents.
