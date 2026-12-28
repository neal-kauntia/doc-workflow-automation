import streamlit as st
from rag import index_all, documents, ask
from auth import require_login
require_login()

st.title("Ask your documents")
index_all()

choice = st.selectbox("Search in", ["All documents"] + documents())
question = st.text_input("Question")

if st.button("Ask") and question.strip():
    with st.spinner("Searching..."):
        answer, sources = ask(question, None if choice == "All documents" else choice)
    st.write(answer)
    for n, (text, meta) in enumerate(sources, 1):
        with st.expander(f"[{n}] {meta['document']}, page {meta['page']}"):
            st.text(text)