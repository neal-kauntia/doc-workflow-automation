from datetime import date

import streamlit as st

from auth import require_login
from db import list_documents, list_obligations, review
from pipeline import delete, is_loaded, process, same_name
from rag import index_document
from ui import check_badge, choose_workspace, date_badge

if require_login() != "reviewer":
    st.warning("Only reviewers can upload and approve.")
    st.stop()
workspace = choose_workspace("reviewer")

st.title("Contract Obligation Review")
st.caption(f"Workspace: {workspace}")

file = st.file_uploader("Upload a service agreement or statement of work", type=["pdf", "docx"])
version_of, undecided = None, False
if file:
    names = same_name(workspace, file.name)
    if names and not is_loaded(workspace, file.getvalue()):
        separate = "A different document"
        options = {f"A new version of {n}": n for n in names}
        choice = st.radio("A file with this name is already here, with different content. What is this one?",
                          [*options, separate], index=None, key=f"kind-{workspace}-{file.file_id}")
        version_of, undecided = options.get(choice), choice is None
if file and st.button("Extract obligations", disabled=undecided):
    try:
        with st.spinner("Reading..."):
            message, saved = process(workspace, file.name, file.getvalue(), version_of)
            (st.success if saved else st.warning)(message)
    except Exception as e:
        st.error(f"Processing failed: {e}")
    else:
        if saved:
            try:
                for doc in list_documents(workspace):
                    index_document(doc)
            except Exception as e:
                st.warning(f"Saved, but search indexing failed and will be retried on the Ask page: {e}")

st.header("Pending review")
for o in list_obligations(workspace, "pending"):
    i = o["id"]
    with st.form(f"form{i}"):
        pages = f"page {o['page']}" if o["end_page"] == o["page"] else f"pages {o['page']}-{o['end_page']}"
        st.caption(f"{o['document']} (v{o['version']}), {pages} | {o['clause_type']} | "
                   f"{o['party']} | deadline: {o['deadline_text']}")
        date_badge(o)
        check_badge(o)
        if o["version"] < o["latest_version"]:
            st.warning("A newer version of this document has been uploaded.")
        st.info(o["quote"])
        action = st.text_input("Action", o["action"], key=f"a{i}")
        owner = st.text_input("Owner (blank = unassigned)", key=f"o{i}")
        saved_date = date.fromisoformat(o["due_date"]) if o["due_date"] else None
        due = st.date_input("Due date (blank = needs review)", saved_date, key=f"d{i}")
        options = ["Once", "Monthly", "Quarterly", "Yearly", "On event"]
        freq = st.selectbox("Frequency", options,
                            index=options.index(o["frequency"] or "Once"), key=f"f{i}")
        evidence = st.text_input("Evidence required", key=f"e{i}")
        approve = st.form_submit_button("Approve")
        reject = st.form_submit_button("Reject")

    if approve or reject:
        review(i, "approved" if approve else "rejected", action, owner.strip(),
               due.isoformat() if due else None, freq, evidence)
        st.rerun()

st.header("Approved tasks")
st.dataframe(list_obligations(workspace, "approved"), hide_index=True)

st.header("Documents")
st.dataframe(list_documents(workspace), hide_index=True,
             column_order=["name", "version", "type", "parties", "effective_date"])

docs = {f"{d['name']} (v{d['version']})": d for d in list_documents(workspace)}
if docs:
    with st.expander("Delete a document"):
        with st.form("delete", clear_on_submit=True):
            choice = st.selectbox("Document", list(docs))
            sure = st.checkbox("Also delete its suggestions and tasks. This cannot be undone.")
            if st.form_submit_button("Delete"):
                if not sure:
                    st.error("Tick the box to confirm.")
                else:
                    try:
                        delete(docs[choice])
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not delete: {e}")
