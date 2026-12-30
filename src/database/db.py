import bcrypt

from src.database.config import get_supabase

# Supabase returns at most 1000 rows per request by default.
PAGE_SIZE = 1000

# bcrypt only accepts passwords of up to 72 bytes.
MAX_PASSWORD_BYTES = 72


def _fetch_all(build_query):
    """Run a query page by page. build_query must return a fresh, ordered query."""
    rows = []
    while True:
        page = build_query().range(len(rows), len(rows) + PAGE_SIZE - 1).execute().data
        rows.extend(page)
        if len(page) < PAGE_SIZE:
            return rows


def hash_pass(pwd):
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()


def check_pass(pwd, hashed):
    if len(pwd.encode()) > MAX_PASSWORD_BYTES:
        return False
    return bcrypt.checkpw(pwd.encode(), hashed.encode())


# Teachers

def check_teacher_exists(username):
    """Return True when the username is already taken."""
    response = get_supabase().table("teachers").select("username").eq("username", username).execute()
    return len(response.data) > 0


def create_teacher(username, password, name):
    data = {"username": username, "password": hash_pass(password), "name": name}
    return get_supabase().table("teachers").insert(data).execute().data


def teacher_login(username, password):
    response = get_supabase().table("teachers").select("*").eq("username", username).execute()
    if response.data and check_pass(password, response.data[0]["password"]):
        # Never keep the password hash in the session.
        return {k: v for k, v in response.data[0].items() if k != "password"}
    return None


# Students

def get_all_students():
    return _fetch_all(
        lambda: get_supabase().table("students").select("*").order("student_id")
    )


def create_student(new_name, face_embedding=None, voice_embedding=None):
    data = {"name": new_name, "face_embedding": face_embedding, "voice_embedding": voice_embedding}
    return get_supabase().table("students").insert(data).execute().data


# Subjects

def get_subject_by_code(subject_code):
    response = (
        get_supabase().table("subjects")
        .select("subject_id, name, subject_code")
        .eq("subject_code", subject_code)
        .execute()
    )
    return response.data[0] if response.data else None


def create_subject(subject_code, name, section, teacher_id):
    data = {"subject_code": subject_code, "name": name, "section": section, "teacher_id": teacher_id}
    return get_supabase().table("subjects").insert(data).execute().data


def get_teacher_subjects(teacher_id):
    subjects = (
        get_supabase().table("subjects")
        .select("*, subject_student(count)")
        .eq("teacher_id", teacher_id)
        .order("subject_id")
        .execute()
        .data
    )
    if not subjects:
        return []

    sessions = {}
    for log in get_attendance_for_teacher(teacher_id):
        sessions.setdefault(log["subject_id"], set()).add(log["timestamp"])

    for sub in subjects:
        enrolled = sub.pop("subject_student", None)
        sub["total_students"] = enrolled[0].get("count", 0) if enrolled else 0
        sub["total_classes"] = len(sessions.get(sub["subject_id"], ()))

    return subjects


# Enrollment

def is_student_enrolled(student_id, subject_id):
    response = (
        get_supabase().table("subject_student")
        .select("student_id")
        .eq("subject_id", subject_id)
        .eq("student_id", student_id)
        .execute()
    )
    return len(response.data) > 0


def enroll_student_to_subject(student_id, subject_id):
    data = {"student_id": student_id, "subject_id": subject_id}
    return get_supabase().table("subject_student").insert(data).execute().data


def unenroll_student_to_subject(student_id, subject_id):
    response = (
        get_supabase().table("subject_student")
        .delete()
        .eq("student_id", student_id)
        .eq("subject_id", subject_id)
        .execute()
    )
    return response.data


def get_enrolled_students(subject_id):
    rows = _fetch_all(
        lambda: get_supabase().table("subject_student")
        .select("*, students(*)")
        .eq("subject_id", subject_id)
        .order("student_id")
    )
    return [row["students"] for row in rows if row.get("students")]


def get_student_subjects(student_id):
    response = (
        get_supabase().table("subject_student")
        .select("*, subjects(*)")
        .eq("student_id", student_id)
        .execute()
    )
    return response.data


# Attendance

def get_student_attendance(student_id):
    return _fetch_all(
        lambda: get_supabase().table("attendance_logs")
        .select("subject_id, timestamp, is_present")
        .eq("student_id", student_id)
        .order("timestamp")
        .order("subject_id")
    )


def create_attendance(logs):
    return get_supabase().table("attendance_logs").insert(logs).execute().data


def get_attendance_for_teacher(teacher_id):
    return _fetch_all(
        lambda: get_supabase().table("attendance_logs")
        .select("*, subjects!inner(*)")
        .eq("subjects.teacher_id", teacher_id)
        .order("timestamp")
        .order("subject_id")
        .order("student_id")
    )
