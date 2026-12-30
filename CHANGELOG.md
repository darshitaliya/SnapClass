# Changelog

## Unreleased

### Fixed

- "Register Instead" now works on the first click.
- "Go back to Home" now works after opening a join link.
- Voice recognition works again with PyTorch 2.6 and newer.
- Voice attendance no longer crashes when nothing was recorded, and a failed analysis no longer marks everyone absent.
- Voice results can no longer be saved to a different subject.
- Entering an unknown subject code now shows an error.
- Two subjects with the same name or code no longer hide each other or break the page.
- Sideways phone photos are turned upright before faces are scanned.
- Attendance times are shown in the app's timezone.
- Attendance history is complete beyond 1000 records.
- Buttons that cannot be used yet now look disabled.
- Text stays readable for visitors who use dark mode.
- Logging out clears photos and results from the session.

### Security

- Names and subject details are escaped before they are shown.
- Password hashes are no longer kept in the session.
- New teacher passwords need at least 8 characters.

### Changed

- New subject codes must be unique, because students join by code.
- The face models stay loaded when a new student registers, so registration is faster.

### Added

- Automated tests, a database schema and project documentation.
