import logging

import streamlit as st

from src.database.db import create_subject, get_subject_by_code


@st.dialog("Create New Subject")
def create_subject_dialog(teacher_id):
    st.write("Enter the details of the new subject")
    code = st.text_input("Subject Code", placeholder="CS101").strip()
    name = st.text_input("Subject Name", placeholder="Introduction to Computer Science").strip()
    section = st.text_input("Section", placeholder="A").strip()

    if not st.button("Create Subject Now", type="primary", width="stretch"):
        return
    if not (code and name and section):
        st.warning("Please fill in all the fields")
        return

    try:
        # Students join by code alone, so a code can only belong to one subject.
        if get_subject_by_code(code):
            st.error("This subject code is already in use. Please choose another one.")
            return
        create_subject(code, name, section, teacher_id)
    except Exception:
        logging.exception("Could not create subject")
        st.error("Couldn't create the subject. Please try again.")
        return

    st.toast("Subject created successfully!")
    st.rerun()
