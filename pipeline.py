"""Upload -> convert -> extract -> classify -> save."""
import glob
import hashlib
import os
import re
import uuid

from classify import classify
from convert import docx_to_pdf
from db import delete_document, find_by_hash, list_documents, save_document
from extract import extract
from ingest import forget_ocr
from rag import remove_document


def same_name(workspace, filename):
    """Names already used for this file name, including 'name (2).ext' copies."""
    stem, ext = os.path.splitext(os.path.basename(filename))
    pattern = re.compile(re.escape(stem) + r"( \(\d+\))?" + re.escape(ext))
    return sorted({d["name"] for d in list_documents(workspace) if pattern.fullmatch(d["name"])})


def unused_name(workspace, filename):
    stem, ext = os.path.splitext(os.path.basename(filename))
    taken = same_name(workspace, filename)
    name, n = stem + ext, 2
    while name in taken:
        name, n = f"{stem} ({n}){ext}", n + 1
    return name


def is_loaded(workspace, data):
    return find_by_hash(workspace, hashlib.sha256(data).hexdigest()) is not None


def process(workspace, filename, data, version_of=None):
    """Return (message, saved). Nothing is saved if any AI step fails.
    version_of is the existing document name this file updates; without it
    the file is saved as a separate document."""
    name = version_of or unused_name(workspace, filename)
    sha256 = hashlib.sha256(data).hexdigest()
    existing = find_by_hash(workspace, sha256)
    if existing:
        return f"This exact file is already loaded as {existing['name']} (v{existing['version']}).", False

    document_id = uuid.uuid4().hex
    os.makedirs("uploads", exist_ok=True)
    ext = os.path.splitext(name)[1].lower()
    source = os.path.abspath(os.path.join("uploads", document_id + ext))
    path = os.path.abspath(os.path.join("uploads", document_id + ".pdf"))
    try:
        with open(source, "wb") as f:
            f.write(data)
        if ext == ".docx":
            docx_to_pdf(source, path)

        items = extract(path)
        info = classify(path)
        version = save_document(workspace, name, sha256, path, info, items, document_id)
    except Exception:
        discard(document_id, path)       # leave no copy of a failed upload
        raise
    return f"{name} (v{version}): {len(items)} suggestions found.", True


def discard(document_id, path):
    """Remove a document's stored files and saved OCR text."""
    try:
        forget_ocr(path)
    except Exception:
        pass                             # unreadable or missing file
    for file in glob.glob(os.path.join("uploads", document_id + ".*")):
        os.remove(file)


def delete(document):
    """Remove a document everywhere on this computer. The database row goes last,
    so a failed deletion can be tried again."""
    remove_document(document["id"])
    discard(document["id"], document["path"])
    delete_document(document["id"])