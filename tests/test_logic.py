import io
import sys
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image

from src.components.dialog_share_subject import build_join_url
from src.database import db as database
from src.pipelines import face_pipeline, voice_pipeline
from src.utils import build_attendance, format_timestamp, load_image, utc_timestamp


def test_teacher_login_hides_password_hash(db):
    database.create_teacher("asha", "correct horse", "Asha")
    assert db.rows["teachers"][0]["password"] != "correct horse"
    assert database.teacher_login("asha", "wrong") is None
    assert database.teacher_login("asha", "x" * 100) is None
    assert "password" not in database.teacher_login("asha", "correct horse")


def test_large_tables_are_read_completely(db):
    db.rows["students"] = [{"student_id": i, "name": str(i)} for i in range(2500)]
    assert len(database.get_all_students()) == 2500


def test_subject_totals(db):
    database.create_subject("CS1", "Maths", "A", 1)
    database.create_subject("CS2", "Physics", "A", 1)
    database.enroll_student_to_subject(1, 1)
    database.create_attendance([
        {"student_id": s, "subject_id": 1, "timestamp": t, "is_present": True}
        for s in (1, 2) for t in ("t1", "t2")
    ])
    maths, physics = database.get_teacher_subjects(1)
    assert (maths["total_students"], maths["total_classes"]) == (1, 2)
    assert (physics["total_students"], physics["total_classes"]) == (0, 0)


def test_face_matching_only_considers_candidates(db, monkeypatch):
    near, far = np.zeros(128), np.ones(128)
    db.rows["students"] = [
        {"student_id": 1, "face_embedding": near.tolist()},
        {"student_id": 2, "face_embedding": far.tolist()},
        {"student_id": 3, "face_embedding": None},
    ]
    monkeypatch.setattr(face_pipeline, "get_face_embeddings", lambda _: [near + 0.01])
    assert face_pipeline.predict_attendance(None) == ({1: True}, [1, 2], 1)
    assert face_pipeline.predict_attendance(None, {2}) == ({}, [2], 1)
    assert face_pipeline.predict_attendance(None, {9}) == ({}, [], 1)


def test_new_student_is_recognized_without_reloading_models(db, monkeypatch):
    monkeypatch.setattr(face_pipeline, "get_face_embeddings", lambda _: [np.zeros(128)])
    assert face_pipeline.predict_attendance(None)[0] == {}
    database.create_student("Ravi", face_embedding=[0.0] * 128)
    assert face_pipeline.train_classifier() is True
    assert face_pipeline.predict_attendance(None)[0] == {1: True}


def test_identify_speaker():
    voices = {1: [1.0, 0.0], 2: [0.0, 1.0]}
    assert voice_pipeline.identify_speaker(np.array([0.9, 0.1]), voices)[0] == 1
    assert voice_pipeline.identify_speaker(np.array([0.5, 0.5]), voices)[0] is None


def test_voice_model_loads_on_new_pytorch(monkeypatch):
    """Newer PyTorch only reads Resemblyzer's model with weights_only=False."""
    seen = {}

    def load(path, weights_only=True):
        seen["weights_only"] = weights_only

    torch = SimpleNamespace(load=load)
    encoder = SimpleNamespace(VoiceEncoder=lambda device: torch.load("model.pt"))
    monkeypatch.setitem(sys.modules, "torch", torch)
    monkeypatch.setitem(sys.modules, "resemblyzer", encoder)
    voice_pipeline.load_voice_encoder.clear()
    voice_pipeline.load_voice_encoder()
    voice_pipeline.load_voice_encoder.clear()
    assert seen == {"weights_only": False}
    assert torch.load is load


def test_failed_voice_analysis_is_not_an_empty_class(monkeypatch):
    def broken():
        raise RuntimeError("no model")

    monkeypatch.setattr(voice_pipeline, "load_voice_encoder", broken)
    assert voice_pipeline.process_bulk_audio(b"", {1: [1.0]}) is None


def test_build_attendance():
    students = [{"student_id": 1, "name": "A"}, {"student_id": 2, "name": "B"}]
    results, logs = build_attendance(students, 7, {2: "Photo 1"})
    assert [r["Source"] for r in results] == ["-", "Photo 1"]
    assert [entry["is_present"] for entry in logs] == [False, True]
    assert logs[0]["timestamp"] == logs[1]["timestamp"]


@pytest.mark.parametrize("value", [
    "2026-01-01T20:00:00", "2026-01-01T20:00:00+00:00", "2026-01-02T01:30:00.123+05:30",
])
def test_times_are_shown_in_local_time(value):
    assert format_timestamp(value) == "2026-01-02 01:30 AM"
    assert format_timestamp(None) == "N/A"
    assert utc_timestamp().endswith("+00:00")


def test_phone_photos_are_rotated_upright():
    image, out = Image.new("RGB", (40, 20)), io.BytesIO()
    exif = image.getexif()
    exif[274] = 6
    image.save(out, "JPEG", exif=exif)
    assert load_image(out).size == (20, 40)


def test_join_url_escapes_the_code():
    assert build_join_url("CS 1&2").endswith("/?join-code=CS%201%262")
