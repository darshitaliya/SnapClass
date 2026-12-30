import time

import streamlit as st

from src.database.db import enroll_student_to_subject, get_subject_by_code, is_student_enrolled
from src.session import clear_join_code


@st.dialog("Quick Enrollment", on_dismiss=clear_join_code)
def auto_enroll_dialog(subject_code):
    student_id = st.session_state.student_data["student_id"]

    subject = get_subject_by_code(subject_code)
    if not subject:
        st.error("Subject code not found!")
        if st.button("Close"):
            clear_join_code()
            st.rerun()
        return

    if is_student_enrolled(student_id, subject["subject_id"]):
        st.info("You're already enrolled!")
        if st.button("Got it!"):
            clear_join_code()
            st.rerun()
        return

    st.write("Would you like to enroll in this subject?")
    st.text(subject["name"])

    col1, col2 = st.columns(2)
    with col1:
        if st.button("No thanks", width="stretch"):
            clear_join_code()
            st.rerun()
    with col2:
        if st.button("Yes, enroll now!", type="primary", width="stretch"):
            enroll_student_to_subject(student_id, subject["subject_id"])
            st.success("Joined successfully!")
            clear_join_code()
            time.sleep(1)
            st.rerun()
