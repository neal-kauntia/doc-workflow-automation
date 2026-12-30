# Contract Obligation Review

A local MVP for IGPT Applied AI Club Hackathon, Problem Statement 8. It reads a service agreement or statement of work, suggests obligations with the exact source quote and page, and turns human-approved items into tracked tasks.

**This tool supports document review and workflow management. It is not legal advice.**

## The problem

Teams find obligations, deadlines and notice periods by reading long agreements and copying them into spreadsheets. Some are missed. This app drafts them with evidence, and a person approves each one.

On one unseen 8-page agreement it found 21 of 22 obligations, with 68% precision under strict scoring. See [EVALUATION.md](EVALUATION.md).

## Features

- Service agreements and statements of work, as PDF or DOCX (no Microsoft Word needed)
- Scanned pages read with OCR
- Password login with reviewer and viewer roles
- Obligations with clause type, responsible party, frequency, exact quote and page range
- Explicit, relative and calculated deadlines shown as separate badges
- Rule-based check level (High, Medium, Low) to guide review
- Document type, parties and effective date
- Each document has its own ID and file hash: exact duplicates are refused. When a different file has an existing name, the reviewer says whether it is a new version or a separate document
- Workspaces that separate documents, tasks and search, with optional viewer access
- Approve, edit or reject; approved items without an owner show as unassigned
- Dashboard with task status, completion evidence and CSV export
- Question answering with clause-aware chunks and cited passages
- Reviewers can delete a document with its files, suggestions, tasks, search entries and OCR text

## Architecture

```mermaid
flowchart TD
    U[User] --> L[Login: reviewer or viewer]
    L --> UI[Streamlit app]
    UI -->|upload PDF or DOCX| F[(uploads folder)]
    F --> T[PyMuPDF text, or Gemini OCR for scans]
    T --> X[Gemini: obligations and document type]
    X --> V[Quote and date checks]
    V --> DB[(SQLite: contracts.db)]
    DB --> R[Human review]
    R -->|approve or reject| DB
    DB --> D[Dashboard and CSV export]
    T --> C[Clause-aware chunks with headings]
    C --> E[Gemini embeddings]
    E --> VS[(Chroma index)]
    UI -->|question| Q[Retrieve top 5 chunks in the active workspace]
    VS --> Q
    Q --> A[Gemini answer with citations]
```

| Purpose | Model |
|---|---|
| Extraction, classification, answers | `gemini-3.5-flash-lite`, with `gemini-3.8-flash` as fallback |
| Embeddings | `gemini-embedding-2` |

## Setup

Windows:

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

macOS or Linux:

```
python3 -m venv .venv
source .venv/bin/activate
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

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Upload and review screen |
| `pages/dashboard.py`, `pages/ask.py` | Task dashboard and question answering |
| `pipeline.py` | Runs the upload steps in order |
| `convert.py`, `ingest.py` | DOCX conversion, page text and OCR |
| `extract.py`, `classify.py` | Obligations, document type and parties |
| `rag.py`, `chunking.py` | Search index and cited answers |
| `db.py` | SQLite tables and task status |
| `auth.py`, `ui.py` | Login, workspace picker and badges |
| `make_samples.py`, `evaluate.py` | Test documents and accuracy test |

## Demo data

`python make_samples.py` creates fictional agreements, a statement of work, a split-page test, a scanned copy and a DOCX file.

## Evaluation

See [EVALUATION.md](EVALUATION.md). To rerun the extraction test, run `python make_samples.py`, then `python evaluate.py`.

## Known limitations

- Scanned text is checked against the OCR output, not the image, so check the original. Pages mixing typed and pictured text may lose the pictured part.
- DOCX uses LibreOffice if installed. Otherwise a basic converter keeps text, headings and tables but loses layout, automatic numbering, headers and footers. Page numbers refer to the converted PDF.
- Extraction reads each page with the whole next page. A clause running over three or more pages may be cut.
- The model can miss obligations or list permissions as obligations. Every suggestion needs review.
- The check level comes from simple rules. It is not a measure of accuracy.
- A new version does not remove tasks approved from the old one.
- Reminders show only inside the app. No emails are sent.
- Recurring tasks do not create their next occurrence.
- One shared password per role. Workspace access is set per role, not per person.
- Files and databases are not encrypted. Deletion is manual, with no automatic retention period. It does not reach exported CSVs, backups or data already sent to Google, and the search index may keep traces on disk.
- Document text is sent to Google. The free tier may use it to improve Google's products, so use only fictional or public documents.
