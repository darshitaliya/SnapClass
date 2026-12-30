import streamlit as st
from PIL import UnidentifiedImageError

from src.utils import load_image


def _set_tab(tab):
    st.session_state.photo_tab = tab


@st.dialog("Capture or upload photos")
def add_photos_dialog():
    st.write("Add classroom photos to scan for attendance")

    tab = st.session_state.setdefault("photo_tab", "camera")

    t1, t2 = st.columns(2)
    with t1:
        st.button("Camera", type="primary" if tab == "camera" else "tertiary",
                  width="stretch", on_click=_set_tab, args=("camera",))
    with t2:
        st.button("Upload photos", type="primary" if tab == "upload" else "tertiary",
                  width="stretch", on_click=_set_tab, args=("upload",))

    if tab == "camera":
        photo = st.camera_input("Take Snapshot", key="dialog_cam")
        files = [photo] if photo else []
    else:
        files = st.file_uploader("Choose image files", type=["jpg", "png", "jpeg"],
                                 accept_multiple_files=True, key="dialog_upload")

    if files:
        try:
            images = [load_image(f) for f in files]
        except (UnidentifiedImageError, OSError):
            st.error("One of these files isn't a readable image. Remove it and try again.")
        else:
            st.session_state.attendance_images.extend(images)
            st.toast(f"{len(images)} photo(s) added")
            st.rerun()

    st.divider()
    if st.button("Done", type="primary", width="stretch"):
        st.rerun()
