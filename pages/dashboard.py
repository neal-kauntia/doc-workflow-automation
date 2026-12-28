import pandas as pd
import streamlit as st
from tasks import list_tasks, complete, set_due, state
from auth import require_login
role = require_login()

st.title("Dashboard")
window = st.slider("Remind me this many days before", 1, 90, 30)

tasks = list_tasks()
for t in tasks:
    t["state"] = state(t, window)

names = ["Overdue", "Due soon", "Upcoming", "Needs date", "Completed"]
for col, name in zip(st.columns(5), names):
    col.metric(name, sum(t["state"] == name for t in tasks))

for t in tasks:
    if t["state"] in ("Overdue", "Due soon"):
        st.warning(f"{t['state']}: {t['action']} ({t['owner']}, {t['due_date']})")

if tasks:
    table = pd.DataFrame(tasks)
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
        due = st.date_input("Due date", value=None, key=f"d{i}")
        if st.button("Set date", key=f"s{i}") and due:
            set_due(i, due.isoformat())
            st.rerun()
        proof = st.text_input("Completion note", key=f"p{i}")
        if st.button("Mark completed", key=f"c{i}") and proof.strip():
            complete(i, proof.strip())
            st.rerun()