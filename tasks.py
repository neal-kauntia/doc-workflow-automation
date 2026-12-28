from contextlib import closing
from datetime import date
from db import connect

def open_db():
    con = connect()
    con.execute("""CREATE TABLE IF NOT EXISTS tasks (
        obligation_id INTEGER PRIMARY KEY, completed_on TEXT, proof TEXT)""")
    return con

def list_tasks():
    with closing(open_db()) as con:
        return [dict(r) for r in con.execute("""
            SELECT o.id, o.document, o.page, o.action, o.owner, o.due_date,
                   o.frequency, o.evidence, t.completed_on, t.proof
            FROM obligations o LEFT JOIN tasks t ON t.obligation_id = o.id
            WHERE o.status = 'approved'""")]

def complete(oid, proof):
    with closing(open_db()) as con, con:
        con.execute("INSERT OR REPLACE INTO tasks VALUES (?, ?, ?)",
                    (oid, date.today().isoformat(), proof))

def set_due(oid, due):
    with closing(open_db()) as con, con:
        con.execute("UPDATE obligations SET due_date=? WHERE id=?", (due, oid))

def state(task, window):
    if task["completed_on"]:
        return "Completed"
    if not task["due_date"]:
        return "Needs date"
    days = (date.fromisoformat(task["due_date"]) - date.today()).days
    if days < 0:
        return "Overdue"
    return "Due soon" if days <= window else "Upcoming"