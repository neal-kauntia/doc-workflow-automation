# import os
# from datetime import date
# import streamlit as st
# from db import exists, save, list_obligations, review
# from extract import extract
# from classify import classify_and_save, list_documents
# from auth import require_login
# if require_login() != "reviewer":
#     st.warning("Only reviewers can upload and approve.")
#     st.stop()
# st.title("Contract Obligation Review")

# file = st.file_uploader("Upload a service agreement", type="pdf")
# if file and st.button("Extract obligations"):
#     name = os.path.basename(file.name)
#     if exists(name):
#         st.warning("A document with this name is already loaded.")
#     else:
#         os.makedirs("uploads", exist_ok=True)
#         path = os.path.join("uploads", name)
#         with open(path, "wb") as f:
#             f.write(file.getbuffer())
#         with st.spinner("Reading..."):
#             st.success(f"{save(name, extract(path))} suggestions found")
#             classify_and_save(path, name)

# st.header("Pending review")
# for o in list_obligations("pending"):
#     i = o["id"]
#     with st.form(f"form{i}"):
#         st.caption(f"{o['document']}, page {o['page']} | {o['party']} | "
#                    f"deadline: {o['deadline_text']}")
#         st.info(o["quote"])
#         if not o["verified"]:
#             st.error("Quote not found on this page. Check the document.")
#         action = st.text_input("Action", o["action"], key=f"a{i}")
#         owner = st.text_input("Owner", key=f"o{i}")
#         saved = date.fromisoformat(o["due_date"]) if o["due_date"] else None
#         due = st.date_input("Due date (blank = needs review)", saved, key=f"d{i}")
#         freq = st.selectbox("Frequency", ["Once", "Monthly", "Quarterly", "Yearly", "On event"], key=f"f{i}")
#         evidence = st.text_input("Evidence required", key=f"e{i}")
#         approve = st.form_submit_button("Approve")
#         reject = st.form_submit_button("Reject")

#     if approve and not owner.strip():
#         st.error("Enter an owner before approving.")
#     elif approve or reject:
#         review(i, "approved" if approve else "rejected", action, owner.strip(),
#                due.isoformat() if due else None, freq, evidence)
#         st.rerun()

# st.header("Approved tasks")
# st.dataframe(list_obligations("approved"))
# st.header("Documents")
# st.dataframe(list_documents())

import os
from datetime import date
import pythoncom
import streamlit as st
from docx2pdf import convert
from auth import require_login
from classify import classify_and_save, list_documents
from db import exists, save, list_obligations, review
from extract import extract

if require_login() != "reviewer":
    st.warning("Only reviewers can upload and approve.")
    st.stop()

st.title("Contract Obligation Review")

file = st.file_uploader("Upload a service agreement", type=["pdf", "docx"])
if file and st.button("Extract obligations"):
    original = os.path.basename(file.name)
    stem, ext = os.path.splitext(original)
    name = stem + ".pdf"
    if exists(name):
        st.warning("A document with this name is already loaded.")
    else:
        os.makedirs("uploads", exist_ok=True)
        path = os.path.abspath(os.path.join("uploads", name))
        source = os.path.abspath(os.path.join("uploads", original))
        with open(source, "wb") as f:
            f.write(file.getbuffer())
        try:
            with st.spinner("Reading..."):
                if ext.lower() == ".docx":
                    pythoncom.CoInitialize()   # lets Streamlit control Word
                    convert(source, path)
                st.success(f"{save(name, extract(path))} suggestions found")
                classify_and_save(path, name)
        except Exception as e:
            st.error(f"Processing failed: {e}")

st.header("Pending review")
for o in list_obligations("pending"):
    i = o["id"]
    with st.form(f"form{i}"):
        st.caption(f"{o['document']}, page {o['page']} | {o['party']} | "
                   f"deadline: {o['deadline_text']}")
        st.info(o["quote"])
        if not o["verified"]:
            st.error("Quote not found on this page. Check the document.")
        action = st.text_input("Action", o["action"], key=f"a{i}")
        owner = st.text_input("Owner", key=f"o{i}")
        saved = date.fromisoformat(o["due_date"]) if o["due_date"] else None
        due = st.date_input("Due date (blank = needs review)", saved, key=f"d{i}")
        freq = st.selectbox("Frequency", ["Once", "Monthly", "Quarterly", "Yearly", "On event"], key=f"f{i}")
        evidence = st.text_input("Evidence required", key=f"e{i}")
        approve = st.form_submit_button("Approve")
        reject = st.form_submit_button("Reject")

    if approve and not owner.strip():
        st.error("Enter an owner before approving.")
    elif approve or reject:
        review(i, "approved" if approve else "rejected", action, owner.strip(),
               due.isoformat() if due else None, freq, evidence)
        st.rerun()

st.header("Approved tasks")
st.dataframe(list_obligations("approved"))

st.header("Documents")
st.dataframe(list_documents())