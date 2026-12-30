import streamlit as st


def logout():
    """Clear everything the user left behind, staying on the same portal."""
    login_type = st.session_state.get("login_type")
    st.session_state.clear()
    st.session_state["login_type"] = login_type


def go_home():
    # A leftover join code would send the visitor straight back to the student portal.
    st.query_params.clear()
    st.session_state["login_type"] = None


def clear_join_code():
    st.query_params.clear()
