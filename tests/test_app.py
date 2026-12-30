from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.database import db as database

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def click(at, label):
    next(b for b in at.button if b.label == label).click()
    at.run()
    assert not at.exception
    return at


def labels(at):
    return [b.label for b in at.button]


@pytest.fixture
def app(db):
    return AppTest.from_file(APP, default_timeout=30)


@pytest.fixture
def teacher(app):
    database.create_teacher("asha", "correct horse", "<b>Asha</b>")
    app.session_state["login_type"] = "teacher"
    app.session_state["teacher_data"] = database.teacher_login("asha", "correct horse")
    return app


@pytest.fixture
def student(app):
    app.session_state["login_type"] = "student"
    app.session_state["student_data"] = database.create_student("Ravi")[0]
    return app


def test_home_page(app):
    app.run()
    assert not app.exception
    assert labels(app) == ["Student Portal", "Teacher Portal"]


def test_teacher_can_register_and_log_in(app, db):
    click(app.run(), "Teacher Portal")
    click(app, "Register Instead")
    assert "Register now" in labels(app)  # one click is enough

    for box, value in zip(app.text_input, ["asha", "Asha", "short", "short"]):
        box.set_value(value)
    click(app, "Register now")
    assert db.rows["teachers"] == []

    for box, value in zip(app.text_input, ["asha", "Asha", "correct horse", "correct horse"]):
        box.set_value(value)
    click(app, "Register now")
    assert len(db.rows["teachers"]) == 1

    app.text_input[0].set_value("asha")
    app.text_input[1].set_value("correct horse")
    click(app, "Login")
    assert "Logout" in labels(app)


def test_teacher_tabs_and_logout(teacher, db):
    database.create_subject("CS1", "Maths", "A", 1)
    database.create_subject("CS1", "Maths", "B", 1)
    database.create_attendance([
        {"student_id": 1, "subject_id": 1, "timestamp": "2026-01-01T20:00:00+00:00", "is_present": True},
    ])
    teacher.run()
    assert not teacher.exception
    assert any("&lt;b&gt;Asha" in m.value for m in teacher.markdown)
    click(teacher, "Manage Subjects")
    click(teacher, "Attendance Records")
    assert teacher.dataframe[0].value["Time"][0] == "2026-01-02 01:30 AM"

    click(teacher, "Logout")
    assert "teacher_data" not in teacher.session_state
    assert "attendance_images" not in teacher.session_state


def test_voice_dialog_opens_without_a_recording(teacher, db):
    database.create_subject("CS1", "Maths", "A", 1)
    teacher.session_state["voice_attendance_results"] = ("old", "old")
    click(teacher.run(), "Use Voice Attendance")
    assert teacher.session_state["voice_attendance_results"] is None


def test_student_joins_from_a_link(student, db):
    database.create_subject("CS1", "Maths", "A", 1)
    student.query_params["join-code"] = "CS1"
    click(student.run(), "Yes, enroll now!")
    assert db.rows["subject_student"] == [{"student_id": 1, "subject_id": 1}]
    assert "join-code" not in student.query_params


def test_unknown_subject_code_shows_an_error(student):
    click(student.run(), "Enroll in Subject")
    student.text_input[0].set_value("NOPE")
    click(student, "Enroll now")
    assert "not found" in student.error[0].value


def test_go_home_from_a_join_link(app):
    app.query_params["join-code"] = "CS1"
    click(app.run(), "Go back to Home")
    assert "Teacher Portal" in labels(app)
