import logging

import streamlit as st

from src.components.dialog_auto_enroll import auto_enroll_dialog
from src.database.config import get_supabase
from src.screens.home_screen import home_screen
from src.screens.student_screen import student_screen
from src.screens.teacher_screen import teacher_screen


def main():
    st.set_page_config(
        page_title="SnapClass - Making Attendance faster using AI",
        page_icon="https://i.ibb.co/YTYGn5qV/logo.png",
    )

    try:
        get_supabase()
    except Exception:
        logging.exception("Could not create the Supabase client")
        st.error("SnapClass can't reach its database. Check SUPABASE_URL and SUPABASE_KEY in the app secrets.")
        st.stop()

    st.session_state.setdefault("login_type", None)

    join_code = st.query_params.get("join-code")
    if join_code:
        st.session_state["login_type"] = "student"

    if join_code and "student_data" in st.session_state:
        auto_enroll_dialog(join_code)

    match st.session_state["login_type"]:
        case "teacher":
            teacher_screen()
        case "student":
            student_screen()
        case _:
            home_screen()


main()
