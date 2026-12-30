import pandas as pd
import streamlit as st

from auth import require_login
from db import complete, list_obligations, set_due, set_owner, state
from ui import choose_workspace

role = require_login()
workspace = choose_workspace(role)

st.title("Dashboard")
st.caption(f"Workspace: {workspace}")
window = st.slider("Remind me this many days before", 1, 90, 30)

tasks = list_obligations(workspace, "approved")
for t in tasks:
    t["state"] = state(t, window)

names = ["Overdue", "Due soon", "Upcoming", "Needs date", "Completed"]
for col, name in zip(st.columns(5), names):
    col.metric(name, sum(t["state"] == name for t in tasks))

unassigned = [t for t in tasks if not t["owner"] and t["state"] != "Completed"]
st.metric("Unassigned", len(unassigned))
for t in unassigned:
    st.info(f"No owner: {t['action']} ({t['document']}, page {t['page']})")

for t in tasks:
    if t["state"] in ("Overdue", "Due soon"):
        st.warning(f"{t['state']}: {t['action']} ({t['owner'] or 'unassigned'}, {t['due_date']})")

if tasks:
    columns = ["state", "document", "version", "page", "clause_type", "action", "party", "owner",
               "due_date", "frequency", "evidence", "completed_on", "proof", "quote"]
    table = pd.DataFrame(tasks)[columns]
    st.dataframe(table, hide_index=True)
    st.download_button("Export CSV", table.to_csv(index=False), "obligations.csv")

if role != "reviewer":
    st.stop()

st.header("Update a task")
for t in tasks:
    if t["state"] == "Completed":
        continue
    i = t["id"]
    with st.expander(f"{t['action']} ({t['state']})"):
        owner = st.text_input("Owner", t["owner"] or "", key=f"o{i}")
        if st.button("Set owner", key=f"a{i}") and owner.strip():
            set_owner(i, owner.strip())
            st.rerun()
        due = st.date_input("Due date", value=None, key=f"d{i}")
        if st.button("Set date", key=f"s{i}") and due:
            set_due(i, due.isoformat())
            st.rerun()
        proof = st.text_input("Completion evidence (note or link)", key=f"p{i}")
        if st.button("Mark completed", key=f"c{i}") and proof.strip():
            complete(i, proof.strip())
            st.rerun()
