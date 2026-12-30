from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageOps

from src.database.config import DEFAULT_TIMEZONE, get_setting


def load_image(file):
    """Open a photo as RGB, applying the rotation phones store in EXIF data."""
    return ImageOps.exif_transpose(Image.open(file)).convert("RGB")


def to_array(image):
    return np.array(image)


def utc_timestamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")


def format_timestamp(value):
    """Show a stored timestamp in the app's timezone. Values without an offset are UTC."""
    if not value:
        return "N/A"
    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    zone = ZoneInfo(get_setting("APP_TIMEZONE", DEFAULT_TIMEZONE))
    return moment.astimezone(zone).strftime("%Y-%m-%d %I:%M %p")


def build_attendance(students, subject_id, sources):
    """Build the review rows and the database rows for one class.

    sources maps the id of each present student to the text shown as evidence.
    """
    timestamp = utc_timestamp()
    results, logs = [], []
    for student in students:
        student_id = int(student["student_id"])
        is_present = student_id in sources
        results.append({
            "Name": student["name"],
            "ID": student_id,
            "Source": sources.get(student_id, "-"),
            "Status": "✅ Present" if is_present else "❌ Absent",
        })
        logs.append({
            "student_id": student_id,
            "subject_id": subject_id,
            "timestamp": timestamp,
            "is_present": is_present,
        })
    return results, logs
