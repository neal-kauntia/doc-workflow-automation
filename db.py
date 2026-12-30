"""All database access. Documents have their own ID, so file names can repeat."""
import sqlite3
import uuid
from contextlib import closing
from datetime import date

DB = "contracts.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS workspaces (name TEXT PRIMARY KEY, viewer_access INTEGER);
CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY, workspace TEXT, name TEXT, sha256 TEXT, version INTEGER,
    path TEXT, type TEXT, parties TEXT, effective_date TEXT,
    UNIQUE (workspace, sha256));
CREATE TABLE IF NOT EXISTS obligations (
    id INTEGER PRIMARY KEY, document_id TEXT, page INTEGER, end_page INTEGER,
    clause_type TEXT, party TEXT, action TEXT, due_date TEXT, deadline_text TEXT,
    date_type TEXT, quote TEXT, verified INTEGER, ocr INTEGER,
    owner TEXT, frequency TEXT, evidence TEXT, status TEXT DEFAULT 'pending',
    completed_on TEXT, proof TEXT);
INSERT OR IGNORE INTO workspaces VALUES ('General', 1);
"""


def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def query(sql, args=()):
    with closing(connect()) as con:
        return [dict(r) for r in con.execute(sql, args)]


def run(sql, args=()):
    with closing(connect()) as con, con:
        con.execute(sql, args)


# Workspaces
def create_workspace(name, viewer_access):
    run("INSERT OR IGNORE INTO workspaces VALUES (?, ?)", (name, int(viewer_access)))


def workspace_names(role):
    sql = "SELECT name FROM workspaces"
    if role != "reviewer":
        sql += " WHERE viewer_access = 1"
    return [r["name"] for r in query(sql)]


# Documents
def find_by_hash(workspace, sha256):
    rows = query("SELECT * FROM documents WHERE workspace=? AND sha256=?", (workspace, sha256))
    return rows[0] if rows else None


def save_document(workspace, name, sha256, path, info, items, document_id=None):
    """Save the document and its suggestions together, or not at all."""
    document_id = document_id or uuid.uuid4().hex
    with closing(connect()) as con, con:
        latest = con.execute("SELECT MAX(version) FROM documents WHERE workspace=? AND name=?",
                             (workspace, name)).fetchone()[0]
        version = (latest or 0) + 1
        con.execute("INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?)",
                    (document_id, workspace, name, sha256, version, path, info["type"],
                     info["parties"], info["effective_date"]))
        con.executemany("""INSERT INTO obligations
            (document_id, page, end_page, clause_type, party, action, due_date,
             deadline_text, date_type, quote, verified, ocr, frequency)
            VALUES (:document_id, :page, :end_page, :clause_type, :party, :action, :due_date,
             :deadline_text, :date_type, :quote, :verified, :ocr, :frequency)""",
            [{**i, "document_id": document_id} for i in items])
    return version


def delete_document(document_id):
    with closing(connect()) as con, con:
        con.execute("PRAGMA secure_delete = ON")   # overwrite removed rows
        con.execute("DELETE FROM obligations WHERE document_id=?", (document_id,))
        con.execute("DELETE FROM documents WHERE id=?", (document_id,))


def list_documents(workspace):
    return query("SELECT * FROM documents WHERE workspace=? ORDER BY name, version", (workspace,))


# Obligations and tasks
def list_obligations(workspace, status):
    return query("""SELECT o.*, d.name AS document, d.version,
            (SELECT MAX(version) FROM documents n
             WHERE n.workspace = d.workspace AND n.name = d.name) AS latest_version
        FROM obligations o JOIN documents d ON d.id = o.document_id
        WHERE d.workspace=? AND o.status=? ORDER BY o.id""", (workspace, status))


def review(oid, status, action, owner, due_date, frequency, evidence):
    run("""UPDATE obligations SET status=?, action=?, owner=?, due_date=?,
        frequency=?, evidence=? WHERE id=?""",
        (status, action, owner, due_date, frequency, evidence, oid))


def complete(oid, proof):
    run("UPDATE obligations SET completed_on=?, proof=? WHERE id=?",
        (date.today().isoformat(), proof, oid))


def set_due(oid, due):
    run("UPDATE obligations SET due_date=? WHERE id=?", (due, oid))


def set_owner(oid, owner):
    run("UPDATE obligations SET owner=? WHERE id=?", (owner, oid))


def state(task, window):
    if task["completed_on"]:
        return "Completed"
    if not task["due_date"]:
        return "Needs date"
    days = (date.fromisoformat(task["due_date"]) - date.today()).days
    if days < 0:
        return "Overdue"
    return "Due soon" if days <= window else "Upcoming"
