# SnapClass

[![CI](https://github.com/darshitaliya/SnapClass/actions/workflows/ci.yml/badge.svg)](https://github.com/darshitaliya/SnapClass/actions/workflows/ci.yml)
[![Live app](https://img.shields.io/badge/live-app-5865F2)](https://snapclassproo.streamlit.app)

SnapClass takes classroom attendance from a photo or a voice recording. A teacher photographs the class, the app recognizes the enrolled students, and the teacher reviews the list before saving it.

**[Open the live app](https://snapclassproo.streamlit.app)** (it may take a minute to wake up if nobody has used it recently)

![SnapClass home page with the student and teacher portals](docs/home.png)

## Features

**Teachers**

- Take attendance from one or more classroom photos, or from an audio recording
- Review the present and absent list before anything is saved
- Create subjects and share them with a code, link or QR code
- See past attendance for every class

**Students**

- Register and log in with a photo of their face
- Add an optional voice profile for voice attendance
- Join a subject with a code or link, and leave it at any time
- See how many classes they attended in each subject

## Using SnapClass

1. **Teacher:** open the Teacher Portal, register, and create a subject under **Manage Subjects**.
2. **Teacher:** press **Share Code** and send students the link, code or QR code.
3. **Students:** open the link, take a photo of your face to register, and confirm the subject.
4. **Teacher:** under **Take Attendance**, choose the subject, add classroom photos and press **Run Face Analysis**. You can also press **Use Voice Attendance**.
5. **Teacher:** check the list, then press **Confirm & Save**. Past classes are under **Attendance Records**.

## How it works

| Part | Built with |
| --- | --- |
| Web app | Streamlit |
| Face recognition | dlib: each face becomes 128 numbers, and the closest enrolled student within a distance of 0.6 is a match |
| Voice recognition | Resemblyzer and librosa: the recording is split at silences, and each part is compared with the enrolled voices |
| Database | Supabase (PostgreSQL) |
| Passwords | bcrypt hashes |

Classroom photos and recordings are processed in memory and are not stored. The app stores each student's name and the numbers that describe their face and voice.

## Run it locally

You need Python 3.12 or 3.13, Git, and a free [Supabase](https://supabase.com) project.

1. Get the code and install the packages:

   ```bash
   git clone https://github.com/darshitaliya/SnapClass.git
   cd SnapClass
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

   On Windows, Resemblyzer's `webrtcvad` package is compiled during installation, so you also need the [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/).

2. In a new Supabase project, open the SQL editor and run [`database/schema.sql`](database/schema.sql).

3. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill it in:

   | Name | Required | Meaning |
   | --- | --- | --- |
   | `SUPABASE_URL` | Yes | Your project URL |
   | `SUPABASE_KEY` | Yes | The project's secret (service role) key, which the schema requires |
   | `APP_URL` | No | Address used in share links and QR codes |
   | `APP_TIMEZONE` | No | Timezone for attendance times, `Asia/Kolkata` by default |

   Never commit `secrets.toml`. Git already ignores it.

4. Start the app:

   ```bash
   streamlit run app.py
   ```

## Deploy

1. Push the repository to GitHub.
2. On [Streamlit Community Cloud](https://share.streamlit.io), create an app from the repository with `app.py` as the main file.
3. Paste the contents of your `secrets.toml` into the app's **Secrets** setting. Set `APP_URL` to your own app's address.

The app redeploys each time the deployed branch changes.

## Project structure

```text
app.py                 Starts the app and picks the screen
src/screens/           Home, teacher and student screens
src/components/        Dialogs, cards, header and footer
src/pipelines/         Face and voice recognition
src/database/          Supabase connection and queries
src/ui/                Shared styles
database/schema.sql    Tables for a new Supabase project
docs/                  Images for this page
tests/                 Automated tests
```

## Known limits

- Face login does not check that a live person is in front of the camera, so a photo of a student may be accepted. Do not use it to protect sensitive data.
- Recognition can be wrong, especially with small, dark or turned faces. Teachers should always check the list before saving.
- Face and voice data is personal. Get consent from students, or from their guardians, before registering them.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) to work on the code, [SECURITY.md](SECURITY.md) to report a vulnerability, and [CHANGELOG.md](CHANGELOG.md) for what changed.

## Author

Created by [Darsh Italiya](https://github.com/darshitaliya).
