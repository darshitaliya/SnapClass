# Contributing

Bug reports and improvements are welcome. For a larger change, please open an issue first so we can agree on the approach.

## Set up

Follow [Run it locally](README.md#run-it-locally), then install the development tools:

```bash
pip install -r requirements-dev.txt
```

## Before you open a pull request

```bash
ruff check .
pytest
```

The tests use an in-memory database, so they need no Supabase project and never touch real data. GitHub runs the same checks on every pull request.

## Guidelines

- Keep database queries in `src/database/db.py`.
- Escape anything a user typed before putting it in HTML.
- Never commit secrets, or photos and recordings of real people.
- Add a test when you fix a bug.
