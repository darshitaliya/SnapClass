import io
from urllib.parse import quote

import segno
import streamlit as st

from src.database.config import DEFAULT_APP_URL, get_setting


def build_join_url(subject_code):
    app_url = get_setting("APP_URL", DEFAULT_APP_URL).rstrip("/")
    return f"{app_url}/?join-code={quote(subject_code, safe='')}"


@st.dialog("Share Class Link")
def share_subject_dialog(subject_name, subject_code):
    join_url = build_join_url(subject_code)
    st.text(subject_name)

    out = io.BytesIO()
    segno.make(join_url).save(out, kind="png", scale=10, border=4)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Copy Link")
        st.code(join_url, language="text")
        st.code(subject_code, language="text")
        st.info("Copy this link to share on WhatsApp or email")

    with col2:
        st.markdown("### Scan to Join")
        st.image(out.getvalue(), caption="QR code for joining the class")
