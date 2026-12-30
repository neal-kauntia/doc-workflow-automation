import streamlit as st

from auth import require_login
from db import list_documents
from rag import ask, index_document
from ui import choose_workspace

role = require_login()
workspace = choose_workspace(role)

st.title("Ask your documents")
st.caption(f"Workspace: {workspace}")
docs = list_documents(workspace)
if not docs:
    st.info("No documents in this workspace yet.")
    st.stop()

with st.spinner("Preparing documents..."):
    for doc in docs:
        index_document(doc)

labels = {f"{d['name']} (v{d['version']})": d["id"] for d in docs}
choice = st.selectbox("Search in", ["All documents"] + list(labels))
question = st.text_input("Question")

if st.button("Ask") and question.strip():
    with st.spinner("Searching..."):
        answer, sources = ask(question, workspace, labels.get(choice))
    st.write(answer)
    for n, (text, meta) in enumerate(sources, 1):
        with st.expander(f"[{n}] {meta['document']}, page {meta['page']}"):
            st.text(text)
