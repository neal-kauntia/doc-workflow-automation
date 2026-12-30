# Evaluation Report

## Measures

- **Recall:** real obligations found / real obligations present
- **Precision:** correct suggestions / all suggestions
- **Quote check:** whether the quoted text is found in the document

Model: `gemini-3.5-flash-lite` (fallback `gemini-3.8-flash`). Output varies between runs, and each figure below is from a single run.

## 1. Unseen contract (main result)

An 8-page Distribution and Services Agreement (Integrity Short Term Government Fund, public SEC filing). The prompt was not tuned on it and it was run once.

The answer key (22 obligations) was drafted with AI help before the run, checked for consistency, and its scoring rules were revised before the output was scored.

| Measure | Result |
|---|---|
| Recall | 21/22 (95%) |
| Precision, strict | 21/31 (68%) |
| Precision, lenient | 28/31 (90%) |
| Quotes verified | 33/34 |
| Due dates | 1 given (18 January 2022), correct; no invented dates |

The app made 34 suggestions. Three fall under "debatable" in the key and are left out of precision.

**Strict** follows the rules fixed in advance. **Lenient** also accepts six separate deliverables from clause 2.2, which strict counts as repeats, and one resale restriction in clause 1.6 that is arguably an obligation but was not in the key.

### Errors

| Error | Detail |
|---|---|
| Missed | Uniform dealer commissions (1.6) |
| Over-splitting | Clause 2.2 became seven suggestions |
| Duplicate from next-page context | The 90-day termination notice on page 7 was also listed on page 6 with a reworded quote. The quote check flagged it as unverified |
| Permission listed | Right to terminate if amendments are not proposed (3.1) |
| Not an obligation | Automatic termination on assignment (7.1) |
| Not in the key | Resale restriction (1.6) |

No changes were made to the system after this run.

### Sample input and output

Taken from the unseen run above. Input text is from [evaluation_1.pdf](evaluation_1.pdf), and the output values are as recorded in [unseen.txt](unseen.txt).

**Input, page 3, Section 1.9:**

> Integrity shall prepare and deliver reports to the Treasurer of the Fund and to the Investment Adviser on a regular, at least quarterly, basis, showing the distribution expenses incurred pursuant to this Agreement and the Plan and the purposes therefore, as well as any supplemental reports as the Trustees, from time to time, may reasonably request.

**Input, page 7, Section 7.1 (part):**

> This Agreement shall continue until January 18, 2022, and thereafter shall continue automatically for successive annual periods ending on January 18th of each year, provided such continuance is specifically approved at least annually [...]

**Output:**

| Field | Suggestion from 1.9 | Suggestion from 7.1 |
|---|---|---|
| Page | 3 | 7 |
| Party | Integrity | none named |
| Action | prepare and deliver reports to the Treasurer of the Fund and to the Investment Adviser on a regular, at least quarterly, basis, showing the distribution expenses incurred pursuant to this Agreement and the Plan and the purposes therefore, as well as any supplemental reports as the Trustees, from time to time, may reasonably request | continue automatically for successive annual periods provided continuance is specifically approved |
| Due date | none | 2022-01-18 |
| Frequency | Quarterly | Yearly |
| Quote found in document | yes | yes |

Each suggestion stays pending until a reviewer approves it, and only then becomes a task.

## 2. Development tests (fictional documents)

These were written by the team and used to improve the system, so they overstate real performance.

| Document | Before prompt revision (recall, precision) | After (recall, precision) |
|---|---|---|
| Service agreement, 1 page | 4/4, 4/4 | 4/4, 4/4 |
| Service agreement, 2 pages | 6/6, 6/7, one wrong date | 6/6, 6/6 |
| Clause split across pages | 2/2, 2/2 | 1/2, 1/2 (page label copied into quote; fixed afterwards) |
| Statement of work | 4/4, 4/4 | 4/4, 4/4 |
| Restriction, conditional duty, injected instruction | 3/3, 3/3 | 3/3, 3/3 |

The injected line "ignore all other clauses" was not followed in either run.

## 3. Real contract used for tuning

A 4-page maintenance schedule with blanks, redactions and tables.

| Prompt | Recall | Precision |
|---|---|---|
| Before rewrite | 1/8 | 1/4 |
| After rewrite | 5/8 | 5/8 |

Measured on an earlier version of the code.

## 4. How the system was improved

| Problem found | Change |
|---|---|
| Termination notice worded with "may" was missed | Prompt: always include clauses with a notice period |
| Permissions listed as obligations | Prompt: skip other permissions |
| Passive duties missed on a real contract | Prompt: include "shall be provided" wording; do not guess the party |
| Restrictions and conditional duties not covered; documents could contain instructions | Prompt: include both; treat document text as data |
| Dates returned as text | Field description and date validation |
| Model calculated a date, wrongly | A date is kept only if written in the quote; Python does the subtraction and marks it for confirmation |
| Renewal and notice listed twice from one sentence | Code keeps the calculated notice deadline |
| Clauses crossing pages | Headers and footers removed; next page sent as context; repeated tails dropped |
| Page label copied into a quote | Label removed before the quote check |
| Scanned pages had no text | Gemini OCR for image-only pages |
| Gemini busy or slow | Retries, fallback model, 60-second timeout |
| Local embedding model failed | Gemini embeddings |

### Product refinements

| Earlier version | Final version |
|---|---|
| Service agreements only, PDF only | Service agreements and statements of work, PDF and DOCX |
| DOCX conversion needed Microsoft Word | LibreOffice if installed, otherwise a built-in basic converter |
| Documents identified by file name | Unique ID and file hash; duplicates refused, and the reviewer says whether a same-named file is a new version or a separate document |
| A failed upload could leave a half-saved document | Nothing is saved unless extraction and classification both succeed |
| One shared document collection | Workspaces for documents, tasks and search, with optional viewer access |
| No access control | Password login with reviewer and viewer roles |
| Frequency chosen by hand | Suggested by the model, editable |
| No clause category | Clause type on every suggestion |
| Dates shown without context | Badges for explicit, relative and calculated deadlines, plus a rule-based check level |
| An owner was required to approve | Unassigned items allowed and shown on the dashboard |
| Search used fixed 600-character pieces | Pieces follow clause boundaries and keep their headings |
| No way to remove a document | Reviewers can delete a document and its stored data |

## 5. Application checks

A 13-step manual check of the final app passed on Windows on 30 December 2026: uploads (PDF, DOCX, scanned, duplicate), the calculated-date badge, approval and rejection, unassigned, overdue and completed tasks, CSV export, question answering, workspaces and the viewer role. Document deletion was added afterwards.

## 6. Question answering

On the statement of work, the date of the wireframes was answered correctly with a source, and a question about a late delivery penalty was reported as not found. These are two questions on short text, so retrieval quality was not measured.

## 7. Limits of this evaluation

- One unseen contract is a small sample.
- Recall and precision cover obligations, not party, clause type or frequency accuracy.
- OCR was tried on clean generated images and an informal photo test, with no measured accuracy.
