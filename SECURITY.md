# Security

## Report a vulnerability

Please do not open a public issue. Use **Security → Report a vulnerability** on the [GitHub repository](https://github.com/darshitaliya/SnapClass/security), or contact [@darshitaliya](https://github.com/darshitaliya) privately if that option is not shown. Include the steps to reproduce the problem.

Only the latest version on `main` is supported.

## Running your own copy

- SnapClass stores face and voice data. Treat the database as sensitive.
- Keep row level security on, as in `database/schema.sql`, and keep the secret key only in Streamlit secrets.
- If a key is ever exposed, replace it in Supabase right away.
- Face login has no liveness check, so a photo of a student may be accepted.
