"""Shared screen pieces."""
import streamlit as st
from db import create_workspace, workspace_names


def choose_workspace(role):
    names = workspace_names(role)
    if not names:
        st.warning("You do not have access to any workspace.")
        st.stop()
    current = st.session_state.get("workspace")
    index = names.index(current) if current in names else 0
    st.session_state.workspace = st.sidebar.selectbox("Workspace", names, index=index)
    if role == "reviewer":
        with st.sidebar.form("new_workspace", clear_on_submit=True):
            name = st.text_input("New workspace")
            viewers = st.checkbox("Viewers can see it", value=True)
            if st.form_submit_button("Create") and name.strip():
                create_workspace(name.strip(), viewers)
                st.session_state.workspace = name.strip()
                st.rerun()
    return st.session_state.workspace


def date_badge(o):
    if o["date_type"] == "inferred":
        st.badge("Calculated date: needs confirmation", color="orange")
    elif o["due_date"]:
        st.badge("Explicit date", color="green")
    elif o["date_type"] == "relative":
        st.badge("Relative deadline: no calendar date", color="blue")
    elif o["date_type"] == "explicit":
        st.badge("Date mentioned: check manually", color="orange")
    else:
        st.badge("No deadline", color="gray")


def check_level(o):
    """A rule-based review priority. It is not the model's accuracy or probability."""
    reasons = []
    if not o["verified"]:
        return "Low", ["quote not found in the document"]
    if not o["party"]:
        reasons.append("no responsible party")
    if o["date_type"] == "inferred":
        reasons.append("calculated date")
    if o["ocr"]:
        reasons.append("text read by OCR")
    return ("Medium" if reasons else "High"), reasons


def check_badge(o):
    level, reasons = check_level(o)
    color = {"High": "green", "Medium": "orange", "Low": "red"}[level]
    st.badge(f"Check level: {level}" + (f" ({', '.join(reasons)})" if reasons else ""), color=color)
