import pandas as pd
import streamlit as st

from src.components.dialog_attendance_results import show_attendance_result
from src.database.db import get_enrolled_students
from src.pipelines.voice_pipeline import process_bulk_audio
from src.utils import build_attendance


def _analyze(audio_bytes, subject_id):
    students = get_enrolled_students(subject_id)
    if not students:
        st.warning("No students enrolled in this subject")
        return None

    voices = {
        int(s["student_id"]): s["voice_embedding"]
        for s in students if s.get("voice_embedding")
    }
    if not voices:
        st.error("No enrolled students have a voice profile")
        return None

    scores = process_bulk_audio(audio_bytes, voices)
    if scores is None:
        return None

    sources = {sid: f"Voice match {score:.0%}" for sid, score in scores.items()}
    results, logs = build_attendance(students, subject_id, sources)
    return pd.DataFrame(results), logs


@st.dialog("Voice Attendance")
def voice_attendance_dialog(selected_subject_id):
    st.write("Record students saying “I am present”, one at a time. SnapClass will recognize each voice.")

    audio_data = st.audio_input("Record classroom audio")

    if st.button("Analyze Audio", width="stretch", type="primary", disabled=audio_data is None):
        with st.spinner("Processing audio..."):
            st.session_state.voice_attendance_results = _analyze(audio_data.getvalue(), selected_subject_id)

    if st.session_state.get("voice_attendance_results"):
        st.divider()
        show_attendance_result(*st.session_state.voice_attendance_results)
