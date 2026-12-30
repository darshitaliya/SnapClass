-- SnapClass tables, for setting up a new Supabase project.
-- Run this once in the Supabase SQL editor.

create table if not exists teachers (
    teacher_id bigint generated always as identity primary key,
    username   text not null unique,
    password   text not null,          -- bcrypt hash
    name       text not null,
    created_at timestamptz not null default now()
);

create table if not exists students (
    student_id      bigint generated always as identity primary key,
    name            text not null,
    face_embedding  jsonb,             -- 128 numbers from dlib
    voice_embedding jsonb,             -- 256 numbers from Resemblyzer
    created_at      timestamptz not null default now()
);

create table if not exists subjects (
    subject_id   bigint generated always as identity primary key,
    subject_code text not null unique,
    name         text not null,
    section      text not null,
    teacher_id   bigint not null references teachers (teacher_id) on delete cascade,
    created_at   timestamptz not null default now()
);

create table if not exists subject_student (
    student_id bigint not null references students (student_id) on delete cascade,
    subject_id bigint not null references subjects (subject_id) on delete cascade,
    primary key (student_id, subject_id)
);

create table if not exists attendance_logs (
    id          bigint generated always as identity primary key,
    student_id  bigint not null references students (student_id) on delete cascade,
    subject_id  bigint not null references subjects (subject_id) on delete cascade,
    "timestamp" timestamptz not null default now(),
    is_present  boolean not null default false
);

create index if not exists attendance_logs_student_idx on attendance_logs (student_id);
create index if not exists attendance_logs_subject_idx on attendance_logs (subject_id, "timestamp");

-- These tables hold password hashes and biometric data. With row level security on
-- and no policies, only the server-side secret (service role) key can read them.
alter table teachers enable row level security;
alter table students enable row level security;
alter table subjects enable row level security;
alter table subject_student enable row level security;
alter table attendance_logs enable row level security;
