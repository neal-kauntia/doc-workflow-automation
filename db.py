# import sqlite3
# from contextlib import closing

# def connect():
#     con = sqlite3.connect("app.db")
#     con.row_factory = sqlite3.Row
#     con.execute("""CREATE TABLE IF NOT EXISTS obligations (
#         id INTEGER PRIMARY KEY,
#         document TEXT, page INTEGER, party TEXT, action TEXT,
#         due_date TEXT, deadline_text TEXT, date_type TEXT,
#         quote TEXT, verified INTEGER,
#         status TEXT DEFAULT 'pending')""")
#     return con

# def save(document, items):
#     with closing(connect()) as con, con:
#         if con.execute("SELECT 1 FROM obligations WHERE document=?", (document,)).fetchone():
#             return 0   # already loaded, avoid duplicates
#         con.executemany("""INSERT INTO obligations
#             (document, page, party, action, due_date, deadline_text, date_type, quote, verified)
#             VALUES (:document, :page, :party, :action, :due_date, :deadline_text,
#                     :date_type, :quote, :verified)""",
#             [{**i, "document": document} for i in items])
#         return len(items)

# def list_obligations():
#     with closing(connect()) as con:
#         return [dict(r) for r in con.execute("SELECT * FROM obligations")]

# def set_status(oid, status):
#     with closing(connect()) as con, con:
#         con.execute("UPDATE obligations SET status=? WHERE id=?", (status, oid))

import sqlite3
from contextlib import closing

def connect():
    con = sqlite3.connect("app.db")
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS obligations (
        id INTEGER PRIMARY KEY,
        document TEXT, page INTEGER, party TEXT, action TEXT,
        due_date TEXT, deadline_text TEXT, date_type TEXT,
        quote TEXT, verified INTEGER,
        owner TEXT, frequency TEXT, evidence TEXT,
        status TEXT DEFAULT 'pending')""")
    return con

def exists(document):
    with closing(connect()) as con:
        return con.execute("SELECT 1 FROM obligations WHERE document=?",
                           (document,)).fetchone() is not None

def save(document, items):
    if exists(document):
        return 0
    with closing(connect()) as con, con:
        con.executemany("""INSERT INTO obligations
            (document, page, party, action, due_date, deadline_text, date_type, quote, verified)
            VALUES (:document, :page, :party, :action, :due_date, :deadline_text,
                    :date_type, :quote, :verified)""",
            [{**i, "document": document} for i in items])
    return len(items)

def list_obligations(status):
    with closing(connect()) as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM obligations WHERE status=?", (status,))]

def review(oid, status, action, owner, due_date, frequency, evidence):
    with closing(connect()) as con, con:
        con.execute("""UPDATE obligations SET status=?, action=?, owner=?,
            due_date=?, frequency=?, evidence=? WHERE id=?""",
            (status, action, owner, due_date, frequency, evidence, oid))