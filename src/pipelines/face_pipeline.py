import numpy as np
import streamlit as st

from src.database.db import get_all_students

# Largest distance at which two dlib face embeddings count as the same person.
FACE_MATCH_THRESHOLD = 0.6


@st.cache_resource
def load_dlib_models():
    # Imported here so the rest of the app still starts if dlib is unavailable.
    import dlib
    import face_recognition_models

    detector = dlib.get_frontal_face_detector()
    sp = dlib.shape_predictor(face_recognition_models.pose_predictor_model_location())
    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )
    return detector, sp, facerec


def get_face_embeddings(image_np):
    """Return one 128-value embedding per face found in an RGB image."""
    detector, sp, facerec = load_dlib_models()
    encodings = []
    for face in detector(image_np, 1):
        shape = sp(image_np, face)
        encodings.append(np.array(facerec.compute_face_descriptor(image_np, shape, 1)))
    return encodings


@st.cache_resource(ttl=300)
def get_trained_model():
    """Load every stored face embedding, or None when there are none."""
    X, y = [], []
    for student in get_all_students():
        embedding = student.get("face_embedding")
        if embedding:
            X.append(np.array(embedding))
            y.append(int(student["student_id"]))
    return {"X": X, "y": y} if X else None


def train_classifier():
    """Reload the stored faces, for example after a new student registers."""
    get_trained_model.clear()
    return bool(get_trained_model())


def predict_attendance(class_image_np, candidate_student_ids=None):
    """Match faces to students.

    Returns (detected students, candidate ids, number of faces in the image).
    """
    encodings = get_face_embeddings(class_image_np)
    detected_student = {}

    model_data = get_trained_model()
    if not model_data:
        return detected_student, [], len(encodings)

    candidates = [
        (student_id, embedding)
        for student_id, embedding in zip(model_data["y"], model_data["X"])
        if candidate_student_ids is None or student_id in candidate_student_ids
    ]
    all_students = sorted({student_id for student_id, _ in candidates})
    if not candidates:
        return detected_student, all_students, len(encodings)

    for encoding in encodings:
        distances = [np.linalg.norm(embedding - encoding) for _, embedding in candidates]
        best = int(np.argmin(distances))
        if distances[best] <= FACE_MATCH_THRESHOLD:
            detected_student[candidates[best][0]] = True

    return detected_student, all_students, len(encodings)
