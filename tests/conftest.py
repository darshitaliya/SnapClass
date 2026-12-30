import copy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

KEYS = {"teachers": "teacher_id", "students": "student_id", "subjects": "subject_id"}


class FakeQuery:
    """Enough of the Supabase query builder for the queries in db.py."""

    def __init__(self, db, table):
        self.db, self.table = db, table
        self.columns, self.filters, self.action = "*", [], "select"
        self.payload, self.window = None, (0, 999)

    def select(self, columns):
        self.columns = columns
        return self

    def insert(self, payload):
        self.action, self.payload = "insert", payload
        return self

    def delete(self):
        self.action = "delete"
        return self

    def eq(self, column, value):
        self.filters.append((column, value))
        return self

    def order(self, _column):
        return self

    def range(self, start, end):
        self.window = (start, min(end, start + 999))
        return self

    def _expand(self, row):
        row = copy.deepcopy(row)
        for name in ("subjects", "students"):
            if name in self.columns:
                key = KEYS[name]
                row[name] = next((r for r in self.db.rows[name] if r[key] == row[key]), None)
        if "subject_student(count)" in self.columns:
            count = sum(r["subject_id"] == row["subject_id"] for r in self.db.rows["subject_student"])
            row["subject_student"] = [{"count": count}]
        return row

    def _matches(self, row):
        for column, value in self.filters:
            target = row
            for part in column.split("."):
                target = target[part]
            if target != value:
                return False
        return True

    def execute(self):
        rows = self.db.rows[self.table]
        if self.action == "insert":
            new = copy.deepcopy(self.payload if isinstance(self.payload, list) else [self.payload])
            for row in new:
                if self.table in KEYS:
                    row[KEYS[self.table]] = len(rows) + 1
                rows.append(row)
            return SimpleNamespace(data=new)
        if self.action == "delete":
            gone = [r for r in rows if self._matches(r)]
            self.db.rows[self.table] = [r for r in rows if not self._matches(r)]
            return SimpleNamespace(data=gone)
        found = [r for r in map(self._expand, rows) if self._matches(r)]
        start, end = self.window
        return SimpleNamespace(data=found[start:end + 1])


class FakeSupabase:
    def __init__(self):
        self.rows = {t: [] for t in (*KEYS, "subject_student", "attendance_logs")}

    def table(self, name):
        return FakeQuery(self, name)


@pytest.fixture
def db(monkeypatch):
    import streamlit as st

    import src.database.config as config
    import src.database.db as database

    fake = FakeSupabase()
    monkeypatch.setattr(config, "get_supabase", lambda: fake)
    monkeypatch.setattr(database, "get_supabase", lambda: fake)
    st.cache_resource.clear()
    yield fake
    st.cache_resource.clear()
