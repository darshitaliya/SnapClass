import streamlit as st
from supabase import Client, create_client

DEFAULT_APP_URL = "https://snapclassproo.streamlit.app"
DEFAULT_TIMEZONE = "Asia/Kolkata"


def get_setting(name, default=None):
    """Read an optional value from Streamlit secrets."""
    try:
        return st.secrets.get(name, default)
    except FileNotFoundError:
        return default


@st.cache_resource
def get_supabase() -> Client:
    url = get_setting("SUPABASE_URL")
    key = get_setting("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError("SUPABASE_URL and SUPABASE_KEY must be set in Streamlit secrets")
    return create_client(url, key)
