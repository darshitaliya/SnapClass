import time

import streamlit as st

from src.database.db import enroll_student_to_subject, get_subject_by_code, is_student_enrolled


@st.dialog("Enroll in Subject")
def enroll_dialog():
    st.write("Enter the subject code provided by your teacher to enroll")
    join_code = st.text_input("Subject Code", placeholder="E.g. CS101").strip()

    if not st.button("Enroll now", type="primary", width="stretch"):
        return
    if not join_code:
        st.warning("Please enter a subject code")
        return

    subject = get_subject_by_code(join_code)
    if not subject:
        st.error("Subject code not found! Check it with your teacher.")
        return

    student_id = st.session_state.student_data["student_id"]
    if is_student_enrolled(student_id, subject["subject_id"]):
        st.warning("You are already enrolled in this subject")
        return

    enroll_student_to_subject(student_id, subject["subject_id"])
    st.success("Successfully enrolled!")
    time.sleep(1)
    st.rerun()
