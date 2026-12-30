import hmac
import os
import streamlit as st
from dotenv import load_dotenv


def require_login():
    load_dotenv()
    if "role" not in st.session_state:
        with st.form("login"):
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            for role in ("reviewer", "viewer"):
                secret = os.getenv(f"{role.upper()}_PASSWORD")
                if secret and hmac.compare_digest(password.encode(), secret.encode()):
                    st.session_state.role = role
                    st.rerun()
            st.error("Wrong password.")
        st.stop()
    st.sidebar.write(f"Logged in as {st.session_state.role}")
    return st.session_state.role
